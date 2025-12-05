# config/settings.py
import os

class Settings:
    # API Configuration
    API_URL = "http://127.0.0.1:5000"
    DASHBOARD_URL = "http://127.0.0.1:7861"
    
    # Vector Database
    VECTORDB_PATH = "./sales_eva_vectordb"
    VOCAB_FILE = "sales_eva_vocab.pkl"
    TFIDF_FILE = "sales_eva_tfidf.pkl"
    
    # Collections
    COLLECTIONS = {
        "offerings": "offerings_and_solutions",
        "success_stories": "success_stories",
        "opportunities": "active_opportunities"
    }
    
    # Model Configuration
    EMBEDDING_DIM = 384
    OLLAMA_MODEL = "llama-3.2-3b-it:latest"
    
    # Security
    PII_PATTERNS = {
        r"\b\d{3}-\d{2}-\d{4}\b": "[SSN]",
        r"\b\d{10}\b": "[PHONE]",
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b": "[EMAIL]",
        r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b": "[IP_ADDRESS]",
    }
    
    PROFANITY_LIST = []  # Add if needed
    
    SALES_CONTEXT_KEYWORDS = [
        "offering", "solution", "accelerator", "case study", "success story",
        "opportunity", "client", "proposal", "pitch", "ROI", "TCV", "deal"
    ]
    
    @classmethod
    def ensure_directories(cls):
        """Create necessary directories"""
        os.makedirs(cls.VECTORDB_PATH, exist_ok=True)

settings = Settings()