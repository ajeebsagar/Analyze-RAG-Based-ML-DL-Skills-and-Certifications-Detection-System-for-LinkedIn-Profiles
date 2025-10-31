#!/usr/bin/env python3
"""
LinkedIn ML/DL Skills Analyzer - Demo Script
Test the system with sample data without requiring LinkedIn credentials
"""

import json
import sys
import os
from pathlib import Path

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from linkedin_rag_system import LinkedInRAGSystem

def create_sample_profiles():
    """Create sample LinkedIn profiles for demonstration"""
    sample_profiles = [
        {
            "url": "https://www.linkedin.com/in/sample-ml-engineer",
            "name": "Sarah Johnson",
            "headline": "Senior Machine Learning Engineer at TechCorp",
            "location": "San Francisco, CA",
            "about": "Experienced ML engineer with expertise in deep learning, computer vision, and NLP. Passionate about building scalable AI solutions.",
            "experience": [
                {
                    "title": "Senior Machine Learning Engineer",
                    "company": "TechCorp",
                    "duration": "2021 - Present"
                },
                {
                    "title": "Data Scientist",
                    "company": "AI Startup",
                    "duration": "2019 - 2021"
                }
            ],
            "education": [
                {
                    "school": "Stanford University",
                    "degree": "Master of Science",
                    "field": "Computer Science",
                    "years": "2017 - 2019"
                }
            ],
            "skills": ["Machine Learning", "Deep Learning", "Python", "TensorFlow", "PyTorch", "Computer Vision", "NLP"],
            "certifications": [
                {
                    "name": "Deep Learning Specialization",
                    "issuer": "Coursera",
                    "date": "2020"
                },
                {
                    "name": "AWS Machine Learning Specialty",
                    "issuer": "Amazon Web Services",
                    "date": "2021"
                }
            ],
            "courses": [
                {
                    "name": "CS229: Machine Learning",
                    "number": "CS229"
                }
            ],
            "projects": [
                {
                    "name": "Image Classification System",
                    "description": "Built a CNN-based image classification system using TensorFlow and achieved 95% accuracy on ImageNet dataset."
                }
            ],
            "scraped_at": "2024-01-01T00:00:00"
        },
        {
            "url": "https://www.linkedin.com/in/sample-data-scientist",
            "name": "Michael Chen",
            "headline": "Data Scientist | Machine Learning | Python",
            "location": "New York, NY",
            "about": "Data scientist with strong background in statistics and machine learning. Experienced in building predictive models and data pipelines.",
            "experience": [
                {
                    "title": "Data Scientist",
                    "company": "DataCorp",
                    "duration": "2020 - Present"
                }
            ],
            "education": [
                {
                    "school": "MIT",
                    "degree": "Bachelor of Science",
                    "field": "Mathematics",
                    "years": "2016 - 2020"
                }
            ],
            "skills": ["Python", "R", "SQL", "Machine Learning", "Statistics", "Pandas", "Scikit-learn"],
            "certifications": [
                {
                    "name": "Google Data Analytics Professional Certificate",
                    "issuer": "Google",
                    "date": "2022"
                }
            ],
            "courses": [],
            "projects": [
                {
                    "name": "Customer Churn Prediction",
                    "description": "Developed a machine learning model to predict customer churn with 88% accuracy using logistic regression and random forests."
                }
            ],
            "scraped_at": "2024-01-01T00:00:00"
        },
        {
            "url": "https://www.linkedin.com/in/sample-software-engineer",
            "name": "David Wilson",
            "headline": "Software Engineer | Full Stack Developer",
            "location": "Seattle, WA",
            "about": "Full-stack software engineer with expertise in web development and cloud technologies. Passionate about clean code and user experience.",
            "experience": [
                {
                    "title": "Software Engineer",
                    "company": "WebCorp",
                    "duration": "2019 - Present"
                }
            ],
            "education": [
                {
                    "school": "University of Washington",
                    "degree": "Bachelor of Science",
                    "field": "Computer Science",
                    "years": "2015 - 2019"
                }
            ],
            "skills": ["JavaScript", "Python", "React", "Node.js", "AWS", "Docker", "Git"],
            "certifications": [],
            "courses": [],
            "projects": [
                {
                    "name": "E-commerce Platform",
                    "description": "Built a full-stack e-commerce platform using React, Node.js, and MongoDB with payment integration."
                }
            ],
            "scraped_at": "2024-01-01T00:00:00"
        },
        {
            "url": "https://www.linkedin.com/in/sample-ai-researcher",
            "name": "Dr. Emily Rodriguez",
            "headline": "AI Research Scientist | Deep Learning | Computer Vision",
            "location": "Boston, MA",
            "about": "Research scientist specializing in deep learning and computer vision. Published multiple papers in top-tier conferences and journals.",
            "experience": [
                {
                    "title": "AI Research Scientist",
                    "company": "ResearchLab",
                    "duration": "2022 - Present"
                },
                {
                    "title": "PhD Student",
                    "company": "MIT",
                    "duration": "2018 - 2022"
                }
            ],
            "education": [
                {
                    "school": "MIT",
                    "degree": "PhD",
                    "field": "Computer Science",
                    "years": "2018 - 2022"
                },
                {
                    "school": "Stanford University",
                    "degree": "Master of Science",
                    "field": "Computer Science",
                    "years": "2016 - 2018"
                }
            ],
            "skills": ["Deep Learning", "Computer Vision", "PyTorch", "TensorFlow", "Python", "C++", "Research"],
            "certifications": [],
            "courses": [
                {
                    "name": "6.869: Computer Vision",
                    "number": "6.869"
                }
            ],
            "projects": [
                {
                    "name": "Object Detection in Medical Images",
                    "description": "Developed a novel deep learning architecture for medical image analysis, achieving state-of-the-art results on multiple datasets."
                }
            ],
            "publications": [
                {
                    "title": "Advanced Deep Learning for Medical Image Analysis",
                    "publisher": "CVPR",
                    "date": "2023"
                }
            ],
            "scraped_at": "2024-01-01T00:00:00"
        },
        {
            "url": "https://www.linkedin.com/in/sample-business-analyst",
            "name": "Lisa Thompson",
            "headline": "Business Analyst | Data Analysis | Excel",
            "location": "Chicago, IL",
            "about": "Business analyst with strong analytical skills and experience in data visualization and business intelligence tools.",
            "experience": [
                {
                    "title": "Business Analyst",
                    "company": "BusinessCorp",
                    "duration": "2021 - Present"
                }
            ],
            "education": [
                {
                    "school": "University of Chicago",
                    "degree": "Bachelor of Science",
                    "field": "Business Administration",
                    "years": "2017 - 2021"
                }
            ],
            "skills": ["Excel", "SQL", "Tableau", "Power BI", "Data Analysis", "Business Intelligence"],
            "certifications": [
                {
                    "name": "Tableau Desktop Specialist",
                    "issuer": "Tableau",
                    "date": "2022"
                }
            ],
            "courses": [],
            "projects": [
                {
                    "name": "Sales Performance Dashboard",
                    "description": "Created comprehensive sales performance dashboards using Tableau to track KPIs and identify trends."
                }
            ],
            "scraped_at": "2024-01-01T00:00:00"
        }
    ]
    
    return sample_profiles

def run_demo():
    """Run the demo with sample data"""
    print("🚀 LinkedIn ML/DL Skills Analyzer - Demo Mode")
    print("=" * 60)
    
    # Set environment variables for demo
    print("\n🔑 Setting up environment variables...")
    os.environ['GROQ_API_KEY'] = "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"
    os.environ['LINKEDIN_EMAIL'] = "ajeebsagar1@gmail.com"
    # Password not needed for demo
    print("✅ Environment variables set successfully (demo mode)")
    print("✅ Environment variables set successfully")
    
    # Create sample profiles
    print("\n📊 Creating sample LinkedIn profiles...")
    sample_profiles = create_sample_profiles()
    print(f"✅ Created {len(sample_profiles)} sample profiles")
    
    # Save sample profiles
    with open("sample_profiles.json", "w", encoding="utf-8") as f:
        json.dump(sample_profiles, f, indent=2, ensure_ascii=False)
    print("💾 Saved sample profiles to sample_profiles.json")
    
    # Initialize RAG system
    print("\n🧠 Initializing RAG system...")
    try:
        rag_system = LinkedInRAGSystem()
        print("✅ RAG system initialized successfully")
    except Exception as e:
        print(f"❌ Error initializing RAG system: {str(e)}")
        print("💡 This might be due to missing OpenAI API key. Continuing with basic analysis...")
        return
    
    # Build vector store
    print("\n🔍 Building vector store...")
    try:
        documents = rag_system.create_documents_from_profiles(sample_profiles)
        rag_system.build_vector_store(documents)
        print("✅ Vector store built successfully")
    except Exception as e:
        print(f"❌ Error building vector store: {str(e)}")
        return
    
    # Analyze profiles
    print("\n📈 Analyzing ML/DL skills...")
    try:
        analyzed_profiles = rag_system.batch_analyze_profiles(sample_profiles)
        print(f"✅ Analysis completed for {len(analyzed_profiles)} profiles")
    except Exception as e:
        print(f"❌ Error during analysis: {str(e)}")
        return
    
    # Generate summary report
    print("\n📋 Generating summary report...")
    try:
        summary_report = rag_system.generate_summary_report(analyzed_profiles)
        print("✅ Summary report generated")
    except Exception as e:
        print(f"❌ Error generating report: {str(e)}")
        return
    
    # Save results
    print("\n💾 Saving results...")
    try:
        rag_system.save_analysis_results(analyzed_profiles, "demo_results")
        print("✅ Results saved to demo_results/ directory")
    except Exception as e:
        print(f"❌ Error saving results: {str(e)}")
        return
    
    # Display summary
    print("\n" + "=" * 60)
    print("📊 DEMO ANALYSIS SUMMARY")
    print("=" * 60)
    
    summary = summary_report.get('summary', {})
    print(f"\n📈 OVERVIEW:")
    print(f"   Total Profiles Analyzed: {summary.get('total_profiles_analyzed', 0)}")
    print(f"   Profiles with ML/DL Skills: {summary.get('profiles_with_ml_dl_skills', 0)}")
    print(f"   Profiles with ML/DL Certifications: {summary.get('profiles_with_ml_dl_certifications', 0)}")
    print(f"   Profiles with ML/DL Courses: {summary.get('profiles_with_ml_dl_courses', 0)}")
    print(f"   Average Confidence Score: {summary.get('average_confidence_score', 0):.3f}")
    print(f"   Percentage with ML/DL Expertise: {summary.get('percentage_with_ml_dl_expertise', 0):.1f}%")
    
    # Show individual results
    print(f"\n👥 INDIVIDUAL RESULTS:")
    for i, profile in enumerate(analyzed_profiles, 1):
        analysis = profile.get('ml_dl_analysis', {})
        print(f"\n   {i}. {profile.get('name', 'Unknown')}")
        print(f"      Headline: {profile.get('headline', 'N/A')}")
        print(f"      ML/DL Skills: {', '.join(analysis.get('ml_dl_skills', []))}")
        print(f"      Certifications: {len(analysis.get('ml_dl_certifications', []))}")
        print(f"      Confidence Score: {analysis.get('confidence_score', 0):.3f}")
        print(f"      Reasoning: {'; '.join(analysis.get('analysis_reasoning', [])[:2])}")
    
    # Show insights
    if summary_report.get('insights'):
        print(f"\n💡 KEY INSIGHTS:")
        for insight in summary_report['insights']:
            print(f"   • {insight}")
    
    print("\n" + "=" * 60)
    print("🎉 Demo completed successfully!")
    print("\n📁 Files created:")
    print("   • sample_profiles.json - Sample LinkedIn profiles")
    print("   • demo_results/ - Analysis results and reports")
    print("   • chroma_db/ - Vector store database")
    print("\n🚀 Next steps:")
    print("   • Run 'streamlit run streamlit_app.py' for interactive interface")
    print("   • Use 'python main.py jsr.csv' for real LinkedIn analysis")
    print("   • Check the README.md for detailed usage instructions")

if __name__ == "__main__":
    import os
    run_demo()
