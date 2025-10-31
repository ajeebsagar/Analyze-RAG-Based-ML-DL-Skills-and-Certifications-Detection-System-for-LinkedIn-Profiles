import json
import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional
import logging
from pathlib import Path
import chromadb
from chromadb.config import Settings

# LangChain imports
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_groq import ChatGroq
from langchain.chains import RetrievalQA, LLMChain
from langchain.prompts import PromptTemplate
from langchain.schema import Document
from langchain.chains.question_answering import load_qa_chain
from langchain.retrievers import ContextualCompressionRetriever
from langchain.retrievers.document_compressors import LLMChainExtractor

# Custom imports
from config import Config
from linkedin_scraper import LinkedInScraper

class LinkedInRAGSystem:
    def __init__(self):
        self.config = Config()
        self.setup_logging()
        self.setup_components()
        
    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('linkedin_rag.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def setup_components(self):
        """Setup RAG system components"""
        try:
            # Initialize embeddings
            self.embeddings = HuggingFaceEmbeddings(
                model_name=self.config.EMBEDDING_MODEL,
                model_kwargs={'device': 'cpu'}
            )
            
            # Initialize text splitter
            self.text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=self.config.CHUNK_SIZE,
                chunk_overlap=self.config.CHUNK_OVERLAP,
                separators=["\n\n", "\n", " ", ""]
            )
            
            # Initialize vector store
            self.vector_store = None
            
            # Initialize LLM if API key is available (Groq or OpenAI)
            if self.config.GROQ_API_KEY:
                self.llm = ChatGroq(
                    api_key=self.config.GROQ_API_KEY,
                    model_name=self.config.GROQ_MODEL,
                    temperature=0.1
                )
                self.logger.info("Groq LLM initialized successfully")
            elif self.config.OPENAI_API_KEY:
                self.llm = ChatGroq(
                    api_key=self.config.OPENAI_API_KEY,
                    model_name=self.config.OPENAI_MODEL,
                    temperature=0.1
                )
                self.logger.info("OpenAI LLM initialized successfully")
            else:
                self.llm = None
                self.logger.warning("No API key found. LLM features will be disabled.")
            
            self.logger.info("RAG system components initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Error setting up RAG components: {str(e)}")
            raise
    
    def create_documents_from_profiles(self, profiles: List[Dict[str, Any]]) -> List[Document]:
        """Convert LinkedIn profiles to LangChain documents"""
        documents = []
        
        for profile in profiles:
            try:
                # Create comprehensive text representation of profile
                profile_text = self._create_profile_text(profile)
                
                # Create metadata
                metadata = {
                    'profile_url': profile.get('url', ''),
                    'name': profile.get('name', ''),
                    'headline': profile.get('headline', ''),
                    'location': profile.get('location', ''),
                    'scraped_at': profile.get('scraped_at', ''),
                    'source': 'linkedin_profile'
                }
                
                # Create document
                doc = Document(
                    page_content=profile_text,
                    metadata=metadata
                )
                documents.append(doc)
                
            except Exception as e:
                self.logger.error(f"Error creating document for profile {profile.get('name', 'Unknown')}: {str(e)}")
                continue
        
        return documents
    
    def _create_profile_text(self, profile: Dict[str, Any]) -> str:
        """Create comprehensive text representation of a profile"""
        text_parts = []
        
        # Basic information
        text_parts.append(f"Name: {profile.get('name', 'N/A')}")
        text_parts.append(f"Headline: {profile.get('headline', 'N/A')}")
        text_parts.append(f"Location: {profile.get('location', 'N/A')}")
        
        # About section
        if profile.get('about') and profile['about'] != "About section not found":
            text_parts.append(f"About: {profile['about']}")
        
        # Experience
        if profile.get('experience'):
            text_parts.append("Work Experience:")
            for exp in profile['experience']:
                text_parts.append(f"- {exp.get('title', 'N/A')} at {exp.get('company', 'N/A')} ({exp.get('duration', 'N/A')})")
        
        # Education
        if profile.get('education'):
            text_parts.append("Education:")
            for edu in profile['education']:
                text_parts.append(f"- {edu.get('degree', 'N/A')} in {edu.get('field', 'N/A')} from {edu.get('school', 'N/A')} ({edu.get('years', 'N/A')})")
        
        # Skills
        if profile.get('skills'):
            text_parts.append(f"Skills: {', '.join(profile['skills'])}")
        
        # Certifications
        if profile.get('certifications'):
            text_parts.append("Certifications:")
            for cert in profile['certifications']:
                text_parts.append(f"- {cert.get('name', 'N/A')} from {cert.get('issuer', 'N/A')} ({cert.get('date', 'N/A')})")
        
        # Courses
        if profile.get('courses'):
            text_parts.append("Courses:")
            for course in profile['courses']:
                text_parts.append(f"- {course.get('name', 'N/A')} ({course.get('number', 'N/A')})")
        
        # Projects
        if profile.get('projects'):
            text_parts.append("Projects:")
            for project in profile['projects']:
                text_parts.append(f"- {project.get('name', 'N/A')}: {project.get('description', 'N/A')}")
        
        # Publications
        if profile.get('publications'):
            text_parts.append("Publications:")
            for pub in profile['publications']:
                text_parts.append(f"- {pub.get('title', 'N/A')} published by {pub.get('publisher', 'N/A')} ({pub.get('date', 'N/A')})")
        
        return "\n".join(text_parts)
    
    def build_vector_store(self, documents: List[Document], persist_directory: str = None):
        """Build and persist vector store from documents"""
        try:
            if not persist_directory:
                persist_directory = self.config.CHROMA_PERSIST_DIR
            
            # Split documents into chunks
            self.logger.info("Splitting documents into chunks...")
            split_docs = self.text_splitter.split_documents(documents)
            self.logger.info(f"Created {len(split_docs)} document chunks")
            
            # Create vector store
            self.logger.info("Creating vector store...")
            self.vector_store = Chroma.from_documents(
                documents=split_docs,
                embedding=self.embeddings,
                persist_directory=persist_directory
            )
            
            # Persist the vector store
            self.vector_store.persist()
            self.logger.info(f"Vector store created and persisted to {persist_directory}")
            
        except Exception as e:
            self.logger.error(f"Error building vector store: {str(e)}")
            raise
    
    def load_existing_vector_store(self, persist_directory: str = None):
        """Load existing vector store from disk"""
        try:
            if not persist_directory:
                persist_directory = self.config.CHROMA_PERSIST_DIR
            
            if Path(persist_directory).exists():
                self.vector_store = Chroma(
                    persist_directory=persist_directory,
                    embedding_function=self.embeddings
                )
                self.logger.info(f"Loaded existing vector store from {persist_directory}")
                return True
            else:
                self.logger.info(f"No existing vector store found at {persist_directory}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error loading vector store: {str(e)}")
            return False
    
    def analyze_ml_dl_skills(self, profile_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze ML/DL skills and certifications in a profile"""
        analysis = {
            'has_ml_dl_certification': False,
            'has_ml_dl_course': False,
            'has_ml_dl_skill': False,
            'ml_dl_certifications': [],
            'ml_dl_courses': [],
            'ml_dl_skills': [],
            'inferred_skills': [],
            'confidence_score': 0.0,
            'analysis_reasoning': []
        }
        
        try:
            # Check for explicit ML/DL skills
            skills = profile_data.get('skills', [])
            for skill in skills:
                skill_lower = skill.lower()
                if any(ml_skill in skill_lower for ml_skill in self.config.ML_SKILLS):
                    analysis['has_ml_dl_skill'] = True
                    analysis['ml_dl_skills'].append(skill)
            
            # Check for ML/DL certifications
            certifications = profile_data.get('certifications', [])
            for cert in certifications:
                cert_text = f"{cert.get('name', '')} {cert.get('issuer', '')}".lower()
                if any(ml_skill in cert_text for ml_skill in self.config.ML_SKILLS):
                    analysis['has_ml_dl_certification'] = True
                    analysis['ml_dl_certifications'].append(cert)
            
            # Check for ML/DL courses
            courses = profile_data.get('courses', [])
            for course in courses:
                course_text = course.get('name', '').lower()
                if any(ml_skill in course_text for ml_skill in self.config.ML_SKILLS):
                    analysis['has_ml_dl_course'] = True
                    analysis['ml_dl_courses'].append(course)
            
            # Advanced inference using RAG
            if self.vector_store and self.llm:
                inferred_skills = self._infer_ml_dl_skills(profile_data)
                analysis['inferred_skills'] = inferred_skills
                
                if inferred_skills:
                    analysis['has_ml_dl_skill'] = True
                    analysis['ml_dl_skills'].extend(inferred_skills)
            
            # Calculate confidence score
            analysis['confidence_score'] = self._calculate_confidence_score(analysis)
            
            # Generate analysis reasoning
            analysis['analysis_reasoning'] = self._generate_analysis_reasoning(analysis)
            
        except Exception as e:
            self.logger.error(f"Error analyzing ML/DL skills: {str(e)}")
            analysis['analysis_reasoning'].append(f"Error during analysis: {str(e)}")
        
        return analysis
    
    def _infer_ml_dl_skills(self, profile_data: Dict[str, Any]) -> List[str]:
        """Use RAG to infer ML/DL skills that might not be explicitly mentioned"""
        try:
            # Create query for skill inference
            profile_text = self._create_profile_text(profile_data)
            
            # Query the vector store for similar profiles with ML/DL skills
            query = "machine learning deep learning artificial intelligence data science skills experience"
            
            # Retrieve relevant documents
            docs = self.vector_store.similarity_search(query, k=5)
            
            # Use LLM to analyze and infer skills
            if self.llm:
                prompt_template = PromptTemplate(
                    input_variables=["profile_text", "context"],
                    template="""
                    Analyze the following LinkedIn profile and infer any machine learning or deep learning skills 
                    that might be implied but not explicitly stated.
                    
                    Profile:
                    {profile_text}
                    
                    Context from similar profiles:
                    {context}
                    
                    Based on the profile content, what ML/DL skills can you infer? Consider:
                    1. Work experience descriptions
                    2. Project descriptions
                    3. Education background
                    4. Tools and technologies mentioned
                    5. Industry context
                    
                    Return only a comma-separated list of inferred skills, or 'None' if no skills can be inferred.
                    """
                )
                
                chain = LLMChain(llm=self.llm, prompt=prompt_template)
                
                context_text = "\n".join([doc.page_content for doc in docs])
                
                result = chain.invoke({
                    "profile_text": profile_text,
                    "context": context_text
                })
                
                # Extract the text from the result
                if hasattr(result, 'content'):
                    result = result.content
                elif hasattr(result, 'text'):
                    result = result.text
                elif isinstance(result, dict) and 'text' in result:
                    result = result['text']
                
                # Parse the result
                if result and result.lower() != 'none':
                    inferred_skills = [skill.strip() for skill in result.split(',')]
                    return inferred_skills
            
        except Exception as e:
            self.logger.error(f"Error inferring ML/DL skills: {str(e)}")
        
        return []
    
    def _calculate_confidence_score(self, analysis: Dict[str, Any]) -> float:
        """Calculate confidence score for the analysis"""
        score = 0.0
        
        # Base scores for different indicators
        if analysis['has_ml_dl_certification']:
            score += 0.4
        if analysis['has_ml_dl_course']:
            score += 0.3
        if analysis['has_ml_dl_skill']:
            score += 0.2
        if analysis['inferred_skills']:
            score += 0.1
        
        # Bonus for multiple indicators
        indicator_count = sum([
            analysis['has_ml_dl_certification'],
            analysis['has_ml_dl_course'],
            analysis['has_ml_dl_skill']
        ])
        
        if indicator_count > 1:
            score += 0.1
        
        return min(score, 1.0)
    
    def _generate_analysis_reasoning(self, analysis: Dict[str, Any]) -> List[str]:
        """Generate human-readable reasoning for the analysis"""
        reasoning = []
        
        if analysis['has_ml_dl_certification']:
            reasoning.append(f"Found {len(analysis['ml_dl_certifications'])} ML/DL certification(s)")
        
        if analysis['has_ml_dl_course']:
            reasoning.append(f"Found {len(analysis['ml_dl_courses'])} ML/DL course(s)")
        
        if analysis['has_ml_dl_skill']:
            reasoning.append(f"Found {len(analysis['ml_dl_skills'])} explicit ML/DL skill(s)")
        
        if analysis['inferred_skills']:
            reasoning.append(f"Inferred {len(analysis['inferred_skills'])} additional ML/DL skill(s) through analysis")
        
        if analysis['confidence_score'] >= 0.8:
            reasoning.append("High confidence in ML/DL expertise")
        elif analysis['confidence_score'] >= 0.6:
            reasoning.append("Moderate confidence in ML/DL expertise")
        elif analysis['confidence_score'] >= 0.4:
            reasoning.append("Low confidence in ML/DL expertise")
        else:
            reasoning.append("No clear evidence of ML/DL expertise")
        
        return reasoning
    
    def batch_analyze_profiles(self, profiles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Analyze multiple profiles for ML/DL skills"""
        analyzed_profiles = []
        
        for i, profile in enumerate(profiles):
            self.logger.info(f"Analyzing profile {i+1}/{len(profiles)}: {profile.get('name', 'Unknown')}")
            
            analysis = self.analyze_ml_dl_skills(profile)
            
            # Combine profile data with analysis
            profile_with_analysis = {
                **profile,
                'ml_dl_analysis': analysis
            }
            
            analyzed_profiles.append(profile_with_analysis)
        
        return analyzed_profiles
    
    def generate_summary_report(self, analyzed_profiles: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate comprehensive summary report"""
        try:
            total_profiles = len(analyzed_profiles)
            
            # Count different types of ML/DL indicators
            profiles_with_certifications = sum(1 for p in analyzed_profiles if p['ml_dl_analysis']['has_ml_dl_certification'])
            profiles_with_courses = sum(1 for p in analyzed_profiles if p['ml_dl_analysis']['has_ml_dl_course'])
            profiles_with_skills = sum(1 for p in analyzed_profiles if p['ml_dl_analysis']['has_ml_dl_skill'])
            
            # Calculate average confidence scores
            confidence_scores = [p['ml_dl_analysis']['confidence_score'] for p in analyzed_profiles]
            avg_confidence = np.mean(confidence_scores) if confidence_scores else 0.0
            
            # Find top profiles by confidence
            top_profiles = sorted(analyzed_profiles, key=lambda x: x['ml_dl_analysis']['confidence_score'], reverse=True)[:10]
            
            # Generate insights
            insights = self._generate_insights(analyzed_profiles)
            
            report = {
                'summary': {
                    'total_profiles_analyzed': total_profiles,
                    'profiles_with_ml_dl_certifications': profiles_with_certifications,
                    'profiles_with_ml_dl_courses': profiles_with_courses,
                    'profiles_with_ml_dl_skills': profiles_with_skills,
                    'average_confidence_score': round(avg_confidence, 3),
                    'percentage_with_ml_dl_expertise': round((profiles_with_skills / total_profiles * 100), 2) if total_profiles > 0 else 0
                },
                'top_profiles': [
                    {
                        'name': p.get('name', 'Unknown'),
                        'headline': p.get('headline', 'N/A'),
                        'confidence_score': p['ml_dl_analysis']['confidence_score'],
                        'ml_dl_skills': p['ml_dl_analysis']['ml_dl_skills'],
                        'certifications': p['ml_dl_analysis']['ml_dl_certifications']
                    }
                    for p in top_profiles
                ],
                'insights': insights,
                'recommendations': self._generate_recommendations(analyzed_profiles)
            }
            
            return report
            
        except Exception as e:
            self.logger.error(f"Error generating summary report: {str(e)}")
            return {}
    
    def _generate_insights(self, analyzed_profiles: List[Dict[str, Any]]) -> List[str]:
        """Generate insights from the analysis"""
        insights = []
        
        try:
            # Skill distribution insights
            all_skills = []
            for profile in analyzed_profiles:
                all_skills.extend(profile['ml_dl_analysis']['ml_dl_skills'])
            
            if all_skills:
                skill_counts = pd.Series(all_skills).value_counts()
                top_skills = skill_counts.head(5)
                insights.append(f"Most common ML/DL skills: {', '.join(top_skills.index.tolist())}")
            
            # Certification insights
            all_certifications = []
            for profile in analyzed_profiles:
                all_certifications.extend(profile['ml_dl_analysis']['ml_dl_certifications'])
            
            if all_certifications:
                cert_issuers = [cert.get('issuer', 'Unknown') for cert in all_certifications]
                issuer_counts = pd.Series(cert_issuers).value_counts()
                top_issuers = issuer_counts.head(3)
                insights.append(f"Top certification issuers: {', '.join(top_issuers.index.tolist())}")
            
            # Confidence distribution insights
            confidence_scores = [p['ml_dl_analysis']['confidence_score'] for p in analyzed_profiles]
            high_confidence = sum(1 for score in confidence_scores if score >= 0.8)
            insights.append(f"High confidence ML/DL expertise found in {high_confidence} profiles")
            
        except Exception as e:
            self.logger.error(f"Error generating insights: {str(e)}")
        
        return insights
    
    def _generate_recommendations(self, analyzed_profiles: List[Dict[str, Any]]) -> List[str]:
        """Generate recommendations based on the analysis"""
        recommendations = []
        
        try:
            # Profile recommendations
            low_confidence_profiles = [p for p in analyzed_profiles if p['ml_dl_analysis']['confidence_score'] < 0.4]
            if low_confidence_profiles:
                recommendations.append(f"Consider further investigation of {len(low_confidence_profiles)} profiles with low confidence scores")
            
            # Skill gap recommendations
            profiles_without_skills = [p for p in analyzed_profiles if not p['ml_dl_analysis']['has_ml_dl_skill']]
            if profiles_without_skills:
                recommendations.append(f"Focus on {len(profiles_without_skills)} profiles that may have hidden ML/DL skills")
            
            # Data quality recommendations
            if len(analyzed_profiles) < 50:
                recommendations.append("Consider expanding the dataset for more comprehensive analysis")
            
        except Exception as e:
            self.logger.error(f"Error generating recommendations: {str(e)}")
        
        return recommendations
    
    def save_analysis_results(self, analyzed_profiles: List[Dict[str, Any]], output_dir: str = None):
        """Save analysis results to various formats"""
        if not output_dir:
            output_dir = self.config.RESULTS_DIR
        
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        try:
            # Save as JSON
            json_file = Path(output_dir) / "linkedin_ml_dl_analysis.json"
            with open(json_file, 'w', encoding='utf-8') as f:
                json.dump(analyzed_profiles, f, indent=2, ensure_ascii=False)
            
            # Save as CSV
            csv_file = Path(output_dir) / "linkedin_ml_dl_analysis.csv"
            self._save_to_csv(analyzed_profiles, csv_file)
            
            # Generate and save summary report
            summary_report = self.generate_summary_report(analyzed_profiles)
            report_file = Path(output_dir) / "summary_report.json"
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(summary_report, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Analysis results saved to {output_dir}")
            
        except Exception as e:
            self.logger.error(f"Error saving analysis results: {str(e)}")
    
    def _save_to_csv(self, analyzed_profiles: List[Dict[str, Any]], csv_file: Path):
        """Save analysis results to CSV format"""
        try:
            # Flatten the data structure for CSV
            flattened_data = []
            
            for profile in analyzed_profiles:
                row = {
                    'name': profile.get('name', ''),
                    'headline': profile.get('headline', ''),
                    'location': profile.get('location', ''),
                    'url': profile.get('url', ''),
                    'has_ml_dl_certification': profile['ml_dl_analysis']['has_ml_dl_certification'],
                    'has_ml_dl_course': profile['ml_dl_analysis']['has_ml_dl_course'],
                    'has_ml_dl_skill': profile['ml_dl_analysis']['has_ml_dl_skill'],
                    'confidence_score': profile['ml_dl_analysis']['confidence_score'],
                    'ml_dl_skills': '; '.join(profile['ml_dl_analysis']['ml_dl_skills']),
                    'ml_dl_certifications': '; '.join([cert.get('name', '') for cert in profile['ml_dl_analysis']['ml_dl_certifications']]),
                    'ml_dl_courses': '; '.join([course.get('name', '') for course in profile['ml_dl_analysis']['ml_dl_courses']]),
                    'inferred_skills': '; '.join(profile['ml_dl_analysis']['inferred_skills']),
                    'analysis_reasoning': '; '.join(profile['ml_dl_analysis']['analysis_reasoning'])
                }
                flattened_data.append(row)
            
            # Create DataFrame and save to CSV
            df = pd.DataFrame(flattened_data)
            df.to_csv(csv_file, index=False, encoding='utf-8')
            
        except Exception as e:
            self.logger.error(f"Error saving to CSV: {str(e)}")

if __name__ == "__main__":
    # Example usage
    rag_system = LinkedInRAGSystem()
    
    try:
        # Load existing vector store or create new one
        if not rag_system.load_existing_vector_store():
            print("No existing vector store found. Please run the scraper first.")
        else:
            print("Vector store loaded successfully!")
            
            # Example analysis (assuming you have scraped profiles)
            # profiles = rag_system.load_scraped_profiles("scraped_profiles.json")
            # analyzed_profiles = rag_system.batch_analyze_profiles(profiles)
            # rag_system.save_analysis_results(analyzed_profiles)
            
    except Exception as e:
        print(f"Error: {str(e)}")
