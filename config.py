import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    # OpenAI Configuration
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    OPENAI_MODEL = "gpt-4-turbo-preview"
    
    # Groq Configuration (Alternative to OpenAI)
    GROQ_API_KEY = os.getenv('GROQ_API_KEY')
    GROQ_MODEL = "llama3-8b-8192"  # Fast and cost-effective model
    
    # LinkedIn Configuration
    LINKEDIN_EMAIL = os.getenv('LINKEDIN_EMAIL')
    LINKEDIN_PASSWORD = os.getenv('LINKEDIN_PASSWORD')
    
    # Database Configuration
    CHROMA_PERSIST_DIR = "./chroma_db"
    
    # Model Configuration
    EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
    CHUNK_SIZE = 1000
    CHUNK_OVERLAP = 200
    
    # ML/DL Skills Keywords
    ML_SKILLS = [
        "machine learning", "ml", "deep learning", "dl", "neural networks",
        "tensorflow", "pytorch", "keras", "scikit-learn", "scikit learn",
        "pandas", "numpy", "matplotlib", "seaborn", "plotly",
        "supervised learning", "unsupervised learning", "reinforcement learning",
        "classification", "regression", "clustering", "natural language processing",
        "nlp", "computer vision", "cv", "data science", "statistics",
        "linear regression", "logistic regression", "random forest", "svm",
        "gradient boosting", "xgboost", "lightgbm", "cnn", "rnn", "lstm",
        "transformer", "bert", "gpt", "attention mechanism", "backpropagation",
        "gradient descent", "overfitting", "cross-validation", "hyperparameter tuning"
    ]
    
    # Course and Certification Keywords
    COURSE_KEYWORDS = [
        "certificate", "certification", "course", "training", "program",
        "coursera", "udemy", "edx", "mit opencourseware", "stanford online",
        "deeplearning.ai", "fast.ai", "data camp", "kaggle", "google",
        "microsoft", "aws", "ibm", "certified", "completion", "graduated",
        "diploma", "degree", "bachelor", "master", "phd", "thesis", "dissertation"
    ]
    
    # University and Institution Keywords
    INSTITUTION_KEYWORDS = [
        "university", "college", "institute", "school", "academy",
        "mit", "stanford", "harvard", "cambridge", "oxford", "berkeley",
        "cmu", "georgia tech", "caltech", "princeton", "yale", "columbia",
        "nyu", "ucla", "usc", "uc berkeley", "uc san diego", "uc irvine"
    ]
    
    # File Paths
    DATA_DIR = "./data"
    MODELS_DIR = "./models"
    RESULTS_DIR = "./results"
    
    # Analysis Settings
    CONFIDENCE_THRESHOLD = 0.7
    MAX_PROFILES_PER_BATCH = 10
    REQUEST_DELAY = 2  # seconds between requests
    
    # Output Settings
    OUTPUT_FORMATS = ["csv", "json", "excel"]
    GENERATE_REPORTS = True
    GENERATE_VISUALIZATIONS = True
