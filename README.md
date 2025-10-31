# 🔍 LinkedIn ML/DL Skills Analyzer

An advanced **RAG (Retrieval-Augmented Generation)** system using **LangChain** to analyze LinkedIn profiles and identify Machine Learning and Deep Learning skills, certifications, and courses.

## 🚀 Features

- **🤖 Intelligent Profile Scraping**: Automated LinkedIn profile data extraction
- **🧠 Advanced RAG Analysis**: Uses LangChain and vector embeddings for skill inference
- **🔍 ML/DL Skill Detection**: Identifies explicit and inferred ML/DL expertise
- **📊 Comprehensive Reporting**: Detailed analysis with confidence scores
- **🎨 Interactive Dashboard**: Streamlit web application with visual insights
- **📈 Smart Inference**: AI-powered skill detection even when not explicitly mentioned

## 🏗️ Architecture

```
LinkedIn Profiles → Scraper → RAG System → Vector Store → Analysis → Reports
     ↓              ↓         ↓           ↓           ↓         ↓
   CSV URLs    Selenium   LangChain   ChromaDB   OpenAI    JSON/CSV
```

## 📋 Prerequisites

- Python 3.8+
- Chrome browser (for LinkedIn scraping)
- OpenAI API key (for advanced LLM features)
- LinkedIn account credentials

## 🛠️ Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd linkedin-rag-ml-dl
   ```

2. **Create and activate virtual environment**
   ```bash
   # Using conda (recommended)
   conda create -n linkedin-rag python=3.11
   conda activate linkedin-rag
   
   # Or using venv
   python -m venv linkedin-rag
   source linkedin-rag/bin/activate  # On Windows: linkedin-rag\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   # Copy the example file
   cp env_example.txt .env
   
   # Edit .env with your credentials
   OPENAI_API_KEY=your_openai_api_key_here
   LINKEDIN_EMAIL=your_linkedin_email@example.com
   LINKEDIN_PASSWORD=your_linkedin_password
   ```

## 🚀 Quick Start

### Option 1: Command Line Interface

1. **Run the complete workflow**
   ```bash
   # Analyze first 10 profiles from your CSV
   python main.py jsr.csv --max-profiles 10
   
   # Skip scraping and analyze existing data
   python main.py jsr.csv --skip-scraping
   ```

2. **View results**
   - Check the `results/` directory for detailed reports
   - View console output for summary statistics

### Option 2: Interactive Web Application

1. **Launch Streamlit app**
   ```bash
   streamlit run streamlit_app.py
   ```

2. **Navigate through the interface**
   - **Home**: Overview and quick stats
   - **Data Collection**: Upload data or scrape LinkedIn profiles
   - **Analysis**: Run RAG analysis with configurable options
   - **Results**: Interactive visualizations and detailed results
   - **Settings**: Configuration and system information

## 📊 How It Works

### 1. Data Collection
- **LinkedIn Scraping**: Uses Selenium to extract profile information
- **Data Processing**: Converts profiles to structured format
- **Storage**: Saves raw data for analysis

### 2. RAG Processing
- **Document Creation**: Converts profiles to LangChain documents
- **Text Chunking**: Splits content into manageable chunks
- **Vector Embeddings**: Creates embeddings using sentence-transformers
- **Vector Store**: Stores embeddings in ChromaDB for similarity search

### 3. Skill Analysis
- **Explicit Detection**: Identifies ML/DL skills mentioned in profiles
- **Certification Analysis**: Detects ML/DL courses and certifications
- **Intelligent Inference**: Uses RAG to infer skills from context
- **Confidence Scoring**: Calculates confidence levels for each assessment

### 4. Reporting
- **Individual Analysis**: Profile-by-profile breakdown
- **Summary Statistics**: Overall metrics and insights
- **Visualizations**: Interactive charts and graphs
- **Export Options**: Multiple output formats (JSON, CSV, Excel)

## 🔧 Configuration

### Environment Variables
- `OPENAI_API_KEY`: Required for LLM-based skill inference
- `LINKEDIN_EMAIL`: LinkedIn login email
- `LINKEDIN_PASSWORD`: LinkedIn login password

### System Settings
- `EMBEDDING_MODEL`: Sentence transformer model for embeddings
- `CHUNK_SIZE`: Text chunk size for processing
- `CHUNK_OVERLAP`: Overlap between text chunks
- `CONFIDENCE_THRESHOLD`: Minimum confidence for skill detection
- `MAX_PROFILES_PER_BATCH`: Batch size for processing
- `REQUEST_DELAY`: Delay between LinkedIn requests

## 📁 Project Structure

```
linkedin-rag-ml-dl/
├── main.py                 # Main workflow script
├── streamlit_app.py        # Web application
├── linkedin_scraper.py     # LinkedIn profile scraper
├── linkedin_rag_system.py  # Core RAG system
├── config.py              # Configuration management
├── requirements.txt        # Python dependencies
├── env_example.txt        # Environment variables template
├── jsr.csv               # Sample LinkedIn URLs
├── results/               # Output directory
├── chroma_db/            # Vector store database
└── README.md             # This file
```

## 🎯 Use Cases

### For Recruiters
- Identify candidates with ML/DL expertise
- Assess skill levels and certifications
- Find hidden talent through intelligent inference

### For HR Professionals
- Analyze workforce ML/DL capabilities
- Plan training and development programs
- Track skill acquisition over time

### For Data Scientists
- Research ML/DL skill trends
- Analyze certification patterns
- Study skill distribution across industries

### For Researchers
- Academic research on professional skills
- Labor market analysis
- Skill gap identification

## 🔍 Advanced Features

### Intelligent Skill Inference
The system can identify ML/DL skills even when they're not explicitly mentioned by:
- Analyzing work experience descriptions
- Examining project descriptions
- Reviewing educational background
- Using contextual clues from similar profiles

### Confidence Scoring
Each skill assessment includes a confidence score based on:
- Explicit skill mentions (40%)
- Course/certification evidence (30%)
- Skill indicators (20%)
- Inferred skills (10%)
- Multiple indicator bonus (10%)

### Multi-Format Output
Results are available in:
- **JSON**: Complete structured data
- **CSV**: Tabular format for analysis
- **Interactive Dashboard**: Real-time exploration
- **Summary Reports**: Executive-level insights

## 🚨 Important Notes

### LinkedIn Terms of Service
- Respect LinkedIn's terms of service
- Use reasonable delays between requests
- Don't overload their servers
- Consider using LinkedIn's official API for production use

### Data Privacy
- Handle personal data responsibly
- Comply with data protection regulations
- Secure your credentials
- Don't share scraped data publicly

### Rate Limiting
- Built-in delays prevent overwhelming servers
- Configurable request delays
- Batch processing for efficiency
- Error handling for rate limit responses

## 🐛 Troubleshooting

### Common Issues

1. **Chrome Driver Issues**
   ```bash
   # Update Chrome and ChromeDriver
   pip install --upgrade webdriver-manager
   ```

2. **LinkedIn Login Failures**
   - Check credentials in `.env` file
   - Verify LinkedIn account status
   - Try manual login first

3. **Memory Issues**
   - Reduce `CHUNK_SIZE` in config
   - Process fewer profiles at once
   - Use `--max-profiles` flag

4. **API Key Errors**
   - Verify OpenAI API key is valid
   - Check account billing status
   - Ensure proper environment variable format

### Performance Optimization

- **Small datasets**: Use default settings
- **Medium datasets**: Increase `CHUNK_SIZE` to 1500
- **Large datasets**: Use batch processing with `--max-profiles`

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **LangChain**: For the RAG framework
- **ChromaDB**: For vector storage
- **Sentence Transformers**: For embeddings
- **Streamlit**: For the web interface
- **Selenium**: For web scraping capabilities

## 📞 Support

For questions and support:
- Create an issue on GitHub
- Check the troubleshooting section
- Review the configuration options

---

**Happy analyzing! 🎉**
