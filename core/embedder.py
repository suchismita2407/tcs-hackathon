# core/embedder.py
import pickle
import os
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from config.settings import settings

class TFIDFEmbedder:
    def __init__(self, max_features=None):
        self.max_features = max_features or settings.EMBEDDING_DIM
        self.vectorizer = TfidfVectorizer(max_features=self.max_features)
        self.is_fitted = False
        self.actual_dimension = 0
        
    def fit(self, documents):
        """Fit vectorizer on documents"""
        # Ensure we have enough documents
        if len(documents) < 10:
            documents = documents + [
                "offering solution cloud AI digital transformation",
                "TCS consulting services implementation",
                "success story case study ROI",
                "opportunity client proposal deal",
                "technology innovation platform"
            ]
        
        self.vectorizer.fit(documents)
        self.is_fitted = True
        self.actual_dimension = len(self.vectorizer.get_feature_names_out())
        print(f"TF-IDF Actual Dimension: {self.actual_dimension}")
        
        # Save vocabulary
        with open(settings.VOCAB_FILE, "wb") as f:
            pickle.dump(self.vectorizer.vocabulary_, f)
        
        # Save vectorizer
        with open(settings.TFIDF_FILE, "wb") as f:
            pickle.dump(self.vectorizer, f)
        
        return self
    
    def load(self):
        """Load pre-trained vectorizer"""
        if os.path.exists(settings.VOCAB_FILE) and os.path.exists(settings.TFIDF_FILE):
            with open(settings.TFIDF_FILE, "rb") as f:
                self.vectorizer = pickle.load(f)
            self.is_fitted = True
            self.actual_dimension = len(self.vectorizer.get_feature_names_out())
            print(f"Loaded TF-IDF with dimension: {self.actual_dimension}")
        return self
    
    def transform(self, text):
        """Transform text to embedding vector with fixed dimension"""
        if not self.is_fitted:
            # Initialize with default vocabulary
            default_docs = [
                "TCS offering solution cloud AI digital transformation",
                "success story case study client implementation",
                "opportunity proposal deal ROI TCV"
            ]
            self.fit(default_docs)
        
        if isinstance(text, str):
            text = [text]
        
        # Transform and ensure fixed dimension
        vector = self.vectorizer.transform(text).toarray()[0]
        
        # Pad or truncate to max_features if needed
        if len(vector) < self.max_features:
            # Pad with zeros
            vector = np.pad(vector, (0, self.max_features - len(vector)), 'constant')
        elif len(vector) > self.max_features:
            # Truncate (shouldn't happen with max_features)
            vector = vector[:self.max_features]
        
        return vector.tolist()
    
    def get_embedding_dim(self):
        """Get embedding dimension"""
        return self.max_features