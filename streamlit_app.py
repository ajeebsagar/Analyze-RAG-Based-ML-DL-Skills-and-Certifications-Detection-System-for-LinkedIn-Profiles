import streamlit as st
import pandas as pd
import json
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import sys
import os

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from linkedin_rag_system import LinkedInRAGSystem
from linkedin_scraper import LinkedInScraper
from config import Config

# Page configuration
st.set_page_config(
    page_title="LinkedIn ML/DL Skills Analyzer",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #0077B5;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #0077B5;
    }
    .success-message {
        background-color: #d4edda;
        color: #155724;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #c3e6cb;
    }
    .warning-message {
        background-color: #fff3cd;
        color: #856404;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #ffeaa7;
    }
</style>
""", unsafe_allow_html=True)

def main():
    st.markdown('<h1 class="main-header">🔍 LinkedIn ML/DL Skills Analyzer</h1>', unsafe_allow_html=True)
    
    # Initialize session state
    if 'rag_system' not in st.session_state:
        st.session_state.rag_system = None
    if 'scraped_profiles' not in st.session_state:
        st.session_state.scraped_profiles = []
    if 'analyzed_profiles' not in st.session_state:
        st.session_state.analyzed_profiles = []
    
    # Sidebar
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox(
        "Choose a page",
        ["🏠 Home", "📊 Data Collection", "🔍 Analysis", "📈 Results", "⚙️ Settings"]
    )
    
    if page == "🏠 Home":
        show_home_page()
    elif page == "📊 Data Collection":
        show_data_collection_page()
    elif page == "🔍 Analysis":
        show_analysis_page()
    elif page == "📈 Results":
        show_results_page()
    elif page == "⚙️ Settings":
        show_settings_page()

def show_home_page():
    st.markdown("## Welcome to LinkedIn ML/DL Skills Analyzer!")
    
    st.markdown("""
    This advanced RAG (Retrieval-Augmented Generation) system analyzes LinkedIn profiles to identify 
    Machine Learning and Deep Learning skills, certifications, and courses.
    
    ### 🚀 Key Features:
    - **Intelligent Profile Scraping**: Automated LinkedIn profile data extraction
    - **Advanced RAG Analysis**: Uses LangChain and vector embeddings for skill inference
    - **ML/DL Skill Detection**: Identifies explicit and inferred ML/DL expertise
    - **Comprehensive Reporting**: Detailed analysis with confidence scores
    - **Interactive Dashboard**: Visual insights and analytics
    
    ### 🔧 How It Works:
    1. **Data Collection**: Scrape LinkedIn profiles using the data collection tool
    2. **RAG Processing**: Build vector embeddings and analyze profiles using LangChain
    3. **Skill Analysis**: Detect ML/DL skills, certifications, and courses
    4. **Intelligent Inference**: Use AI to infer skills that aren't explicitly mentioned
    5. **Results & Insights**: Generate comprehensive reports and visualizations
    
    ### 📊 What You'll Get:
    - Profile-by-profile ML/DL skill analysis
    - Confidence scores for each assessment
    - Inferred skills using advanced NLP
    - Summary statistics and insights
    - Exportable results in multiple formats
    """)
    
    # Quick stats if data exists
    if st.session_state.analyzed_profiles:
        st.markdown("### 📈 Quick Statistics")
        col1, col2, col3, col4 = st.columns(4)
        
        total_profiles = len(st.session_state.analyzed_profiles)
        profiles_with_skills = sum(1 for p in st.session_state.analyzed_profiles if p['ml_dl_analysis']['has_ml_dl_skill'])
        profiles_with_certs = sum(1 for p in st.session_state.analyzed_profiles if p['ml_dl_analysis']['has_ml_dl_certification'])
        avg_confidence = sum(p['ml_dl_analysis']['confidence_score'] for p in st.session_state.analyzed_profiles) / total_profiles
        
        with col1:
            st.metric("Total Profiles", total_profiles)
        with col2:
            st.metric("With ML/DL Skills", profiles_with_skills)
        with col3:
            st.metric("With Certifications", profiles_with_certs)
        with col4:
            st.metric("Avg Confidence", f"{avg_confidence:.2f}")

def show_data_collection_page():
    st.markdown("## 📊 Data Collection")
    
    # File upload section
    st.markdown("### Option 1: Upload Existing Data")
    uploaded_file = st.file_uploader(
        "Upload scraped profiles JSON file",
        type=['json'],
        help="Upload a JSON file containing scraped LinkedIn profiles"
    )
    
    if uploaded_file is not None:
        try:
            data = json.load(uploaded_file)
            st.session_state.scraped_profiles = data
            st.success(f"Successfully loaded {len(data)} profiles!")
            
            # Show sample data
            if st.checkbox("Show sample data"):
                st.json(data[0] if data else {})
                
        except Exception as e:
            st.error(f"Error loading file: {str(e)}")
    
    # LinkedIn scraping section
    st.markdown("### Option 2: Scrape New Profiles")
    
    if st.button("🚀 Start LinkedIn Scraping"):
        if not st.session_state.rag_system:
            try:
                st.session_state.rag_system = LinkedInRAGSystem()
                st.success("RAG system initialized!")
            except Exception as e:
                st.error(f"Error initializing RAG system: {str(e)}")
                return
        
        # Check for LinkedIn credentials
        config = Config()
        if not config.LINKEDIN_EMAIL or not config.LINKEDIN_PASSWORD:
            st.warning("LinkedIn credentials not found. Please set them in your .env file.")
            return
        
        # Scraping interface
        st.markdown("#### LinkedIn Profile Scraping")
        
        # Input method selection
        input_method = st.radio(
            "Choose input method:",
            ["Upload CSV with URLs", "Enter URLs manually", "Use existing jsr.csv"]
        )
        
        if input_method == "Upload CSV with URLs":
            csv_file = st.file_uploader("Upload CSV with LinkedIn URLs", type=['csv'])
            if csv_file:
                df = pd.read_csv(csv_file, header=None)
                profile_urls = df[0].tolist()
                st.write(f"Found {len(profile_urls)} URLs")
                
                if st.button("Start Scraping"):
                    scrape_profiles(profile_urls)
        
        elif input_method == "Enter URLs manually":
            urls_text = st.text_area(
                "Enter LinkedIn profile URLs (one per line):",
                height=150,
                placeholder="https://www.linkedin.com/in/username1\nhttps://www.linkedin.com/in/username2"
            )
            
            if urls_text:
                profile_urls = [url.strip() for url in urls_text.split('\n') if url.strip()]
                st.write(f"Found {len(profile_urls)} URLs")
                
                if st.button("Start Scraping"):
                    scrape_profiles(profile_urls)
        
        elif input_method == "Use existing jsr.csv":
            if Path("jsr.csv").exists():
                df = pd.read_csv("jsr.csv", header=None)
                profile_urls = df[0].tolist()
                st.write(f"Found {len(profile_urls)} URLs in jsr.csv")
                
                if st.button("Start Scraping"):
                    scrape_profiles(profile_urls)
            else:
                st.error("jsr.csv file not found in the current directory.")

def scrape_profiles(profile_urls):
    """Scrape LinkedIn profiles"""
    with st.spinner("Initializing LinkedIn scraper..."):
        try:
            scraper = LinkedInScraper()
            scraper.setup_driver()
            
            if scraper.login_to_linkedin():
                st.success("Successfully logged into LinkedIn!")
                
                # Limit profiles for demo
                max_profiles = st.slider("Maximum profiles to scrape:", 1, len(profile_urls), min(5, len(profile_urls)))
                
                with st.spinner(f"Scraping {max_profiles} profiles..."):
                    profiles = scraper.scrape_multiple_profiles(profile_urls, max_profiles=max_profiles)
                    
                    if profiles:
                        st.session_state.scraped_profiles = profiles
                        st.success(f"Successfully scraped {len(profiles)} profiles!")
                        
                        # Save profiles
                        scraper.save_profiles(profiles, "scraped_profiles.json")
                        
                        # Show sample data
                        if st.checkbox("Show scraped data sample"):
                            st.json(profiles[0] if profiles else {})
                    else:
                        st.error("No profiles were scraped successfully.")
                
                scraper.close()
            else:
                st.error("Failed to login to LinkedIn. Please check your credentials.")
                
        except Exception as e:
            st.error(f"Error during scraping: {str(e)}")

def show_analysis_page():
    st.markdown("## 🔍 Analysis")
    
    if not st.session_state.scraped_profiles:
        st.warning("No profiles loaded. Please collect data first.")
        return
    
    st.markdown(f"### 📊 Loaded Profiles: {len(st.session_state.scraped_profiles)}")
    
    # Initialize RAG system if not already done
    if not st.session_state.rag_system:
        with st.spinner("Initializing RAG system..."):
            try:
                st.session_state.rag_system = LinkedInRAGSystem()
                st.success("RAG system initialized successfully!")
            except Exception as e:
                st.error(f"Error initializing RAG system: {str(e)}")
                return
    
    # Analysis options
    st.markdown("### 🎯 Analysis Options")
    
    col1, col2 = st.columns(2)
    
    with col1:
        build_vector_store = st.checkbox("Build Vector Store", value=True)
        analyze_profiles = st.checkbox("Analyze ML/DL Skills", value=True)
        generate_report = st.checkbox("Generate Summary Report", value=True)
    
    with col2:
        save_results = st.checkbox("Save Results", value=True)
        output_format = st.selectbox("Output Format", ["JSON", "CSV", "Both"])
    
    if st.button("🚀 Start Analysis"):
        with st.spinner("Processing profiles..."):
            try:
                rag_system = st.session_state.rag_system
                
                # Step 1: Build Vector Store
                if build_vector_store:
                    st.info("Building vector store...")
                    documents = rag_system.create_documents_from_profiles(st.session_state.scraped_profiles)
                    rag_system.build_vector_store(documents)
                    st.success("Vector store built successfully!")
                
                # Step 2: Analyze Profiles
                if analyze_profiles:
                    st.info("Analyzing ML/DL skills...")
                    analyzed_profiles = rag_system.batch_analyze_profiles(st.session_state.scraped_profiles)
                    st.session_state.analyzed_profiles = analyzed_profiles
                    st.success(f"Analysis completed for {len(analyzed_profiles)} profiles!")
                
                # Step 3: Generate Report
                if generate_report and st.session_state.analyzed_profiles:
                    st.info("Generating summary report...")
                    summary_report = rag_system.generate_summary_report(st.session_state.analyzed_profiles)
                    st.session_state.summary_report = summary_report
                    st.success("Summary report generated!")
                    
                    # Display summary
                    st.markdown("### 📋 Summary Report")
                    display_summary_report(summary_report)
                
                # Step 4: Save Results
                if save_results and st.session_state.analyzed_profiles:
                    st.info("Saving results...")
                    rag_system.save_analysis_results(st.session_state.analyzed_profiles)
                    st.success("Results saved successfully!")
                
            except Exception as e:
                st.error(f"Error during analysis: {str(e)}")

def display_summary_report(summary_report):
    """Display the summary report in a nice format"""
    if not summary_report:
        return
    
    # Summary metrics
    summary = summary_report.get('summary', {})
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Profiles", summary.get('total_profiles_analyzed', 0))
    with col2:
        st.metric("With ML/DL Skills", summary.get('profiles_with_ml_dl_skills', 0))
    with col3:
        st.metric("With Certifications", summary.get('profiles_with_ml_dl_certifications', 0))
    with col4:
        st.metric("Avg Confidence", f"{summary.get('average_confidence_score', 0):.3f}")
    
    # Top profiles
    if summary_report.get('top_profiles'):
        st.markdown("### 🏆 Top Profiles by Confidence")
        top_df = pd.DataFrame(summary_report['top_profiles'])
        st.dataframe(top_df, use_container_width=True)
    
    # Insights
    if summary_report.get('insights'):
        st.markdown("### 💡 Key Insights")
        for insight in summary_report['insights']:
            st.info(insight)
    
    # Recommendations
    if summary_report.get('recommendations'):
        st.markdown("### 📝 Recommendations")
        for rec in summary_report['recommendations']:
            st.warning(rec)

def show_results_page():
    st.markdown("## 📈 Results & Visualizations")
    
    if not st.session_state.analyzed_profiles:
        st.warning("No analyzed profiles found. Please run the analysis first.")
        return
    
    # Create visualizations
    create_visualizations(st.session_state.analyzed_profiles)
    
    # Detailed results table
    st.markdown("### 📊 Detailed Results")
    
    # Filter options
    col1, col2, col3 = st.columns(3)
    
    with col1:
        confidence_filter = st.slider("Minimum Confidence Score", 0.0, 1.0, 0.0, 0.1)
    
    with col2:
        has_skills = st.checkbox("Has ML/DL Skills", value=True)
    
    with col3:
        has_certifications = st.checkbox("Has Certifications", value=True)
    
    # Apply filters
    filtered_profiles = st.session_state.analyzed_profiles
    
    if has_skills:
        filtered_profiles = [p for p in filtered_profiles if p['ml_dl_analysis']['has_ml_dl_skill']]
    
    if has_certifications:
        filtered_profiles = [p for p in filtered_profiles if p['ml_dl_analysis']['has_ml_dl_certification']]
    
    filtered_profiles = [p for p in filtered_profiles if p['ml_dl_analysis']['confidence_score'] >= confidence_filter]
    
    st.write(f"Showing {len(filtered_profiles)} filtered profiles")
    
    # Create results dataframe
    results_data = []
    for profile in filtered_profiles:
        row = {
            'Name': profile.get('name', 'Unknown'),
            'Headline': profile.get('headline', 'N/A'),
            'Location': profile.get('location', 'N/A'),
            'Confidence Score': f"{profile['ml_dl_analysis']['confidence_score']:.3f}",
            'ML/DL Skills': '; '.join(profile['ml_dl_analysis']['ml_dl_skills']),
            'Certifications': '; '.join([cert.get('name', '') for cert in profile['ml_dl_analysis']['ml_dl_certifications']]),
            'Inferred Skills': '; '.join(profile['ml_dl_analysis']['inferred_skills'])
        }
        results_data.append(row)
    
    if results_data:
        results_df = pd.DataFrame(results_data)
        st.dataframe(results_df, use_container_width=True)
        
        # Download button
        csv = results_df.to_csv(index=False)
        st.download_button(
            label="📥 Download Results as CSV",
            data=csv,
            file_name="linkedin_ml_dl_analysis_results.csv",
            mime="text/csv"
        )
    else:
        st.info("No profiles match the current filters.")

def create_visualizations(analyzed_profiles):
    """Create interactive visualizations"""
    st.markdown("### 📊 Analytics Dashboard")
    
    # Prepare data
    confidence_scores = [p['ml_dl_analysis']['confidence_score'] for p in analyzed_profiles]
    has_skills = [p['ml_dl_analysis']['has_ml_dl_skill'] for p in analyzed_profiles]
    has_certs = [p['ml_dl_analysis']['has_ml_dl_certification'] for p in analyzed_profiles]
    
    # Create columns for charts
    col1, col2 = st.columns(2)
    
    with col1:
        # Confidence score distribution
        fig1 = px.histogram(
            x=confidence_scores,
            nbins=20,
            title="Distribution of Confidence Scores",
            labels={'x': 'Confidence Score', 'y': 'Number of Profiles'}
        )
        st.plotly_chart(fig1, use_container_width=True)
        
        # Skills vs Certifications
        skills_count = sum(has_skills)
        certs_count = sum(has_certs)
        both_count = sum(1 for p in analyzed_profiles if p['ml_dl_analysis']['has_ml_dl_skill'] and p['ml_dl_analysis']['has_ml_dl_certification'])
        
        fig2 = go.Figure(data=[
            go.Bar(x=['Skills Only', 'Certifications Only', 'Both', 'Neither'], 
                   y=[skills_count - both_count, certs_count - both_count, both_count, 
                      len(analyzed_profiles) - skills_count - certs_count + both_count])
        ])
        fig2.update_layout(title="Skills vs Certifications Distribution")
        st.plotly_chart(fig2, use_container_width=True)
    
    with col2:
        # Top skills
        all_skills = []
        for profile in analyzed_profiles:
            all_skills.extend(profile['ml_dl_analysis']['ml_dl_skills'])
        
        if all_skills:
            skill_counts = pd.Series(all_skills).value_counts().head(10)
            fig3 = px.bar(
                x=skill_counts.values,
                y=skill_counts.index,
                orientation='h',
                title="Top 10 ML/DL Skills",
                labels={'x': 'Count', 'y': 'Skill'}
            )
            st.plotly_chart(fig3, use_container_width=True)
        
        # Confidence by category
        categories = []
        for profile in analyzed_profiles:
            if profile['ml_dl_analysis']['has_ml_dl_certification']:
                categories.append('With Certification')
            elif profile['ml_dl_analysis']['has_ml_dl_skill']:
                categories.append('With Skills')
            else:
                categories.append('No ML/DL Evidence')
        
        category_data = pd.DataFrame({
            'Category': categories,
            'Confidence': confidence_scores
        })
        
        fig4 = px.box(
            category_data,
            x='Category',
            y='Confidence',
            title="Confidence Scores by Category"
        )
        st.plotly_chart(fig4, use_container_width=True)

def show_settings_page():
    st.markdown("## ⚙️ Settings")
    
    st.markdown("### 🔑 API Configuration")
    
    # OpenAI API Key
    openai_key = st.text_input(
        "OpenAI API Key",
        type="password",
        help="Enter your OpenAI API key for advanced LLM features"
    )
    
    if openai_key:
        st.success("OpenAI API key configured!")
    
    # LinkedIn Credentials
    st.markdown("### 🔗 LinkedIn Credentials")
    st.info("""
    To use LinkedIn scraping features, you need to set your LinkedIn credentials in a `.env` file:
    
    ```
    LINKEDIN_EMAIL=your_email@example.com
    LINKEDIN_PASSWORD=your_password
    OPENAI_API_KEY=your_openai_api_key
    ```
    
    **Note**: Keep your credentials secure and never commit them to version control.
    """)
    
    # Configuration display
    st.markdown("### 📋 Current Configuration")
    
    try:
        config = Config()
        
        config_data = {
            "Embedding Model": config.EMBEDDING_MODEL,
            "Chunk Size": config.CHUNK_SIZE,
            "Chunk Overlap": config.CHUNK_OVERLAP,
            "Confidence Threshold": config.CONFIDENCE_THRESHOLD,
            "Max Profiles per Batch": config.MAX_PROFILES_PER_BATCH,
            "Request Delay": f"{config.REQUEST_DELAY} seconds"
        }
        
        for key, value in config_data.items():
            st.write(f"**{key}:** {value}")
            
    except Exception as e:
        st.error(f"Error loading configuration: {str(e)}")
    
    # System information
    st.markdown("### 💻 System Information")
    
    import platform
    import sys
    
    sys_info = {
        "Python Version": sys.version,
        "Platform": platform.platform(),
        "Architecture": platform.architecture()[0]
    }
    
    for key, value in sys_info.items():
        st.write(f"**{key}:** {value}")

if __name__ == "__main__":
    main()
