# core/rag_engine.py
from core.embedder import TFIDFEmbedder
from core.vector_store import VectorStore
from config.settings import settings

class RAGEngine:
    def __init__(self):
        self.embedder = TFIDFEmbedder(max_features=settings.EMBEDDING_DIM)
        self.vector_store = VectorStore()
        self.embedding_dim = 0
        
    def initialize(self):
        """Initialize RAG engine"""
        # Load or train TF-IDF
        self.embedder.load()
        self.embedding_dim = self.embedder.get_embedding_dim()
        
        # Initialize collections
        self.vector_store.initialize_collections(self.embedding_dim)
        
        print(f"RAG Engine initialized with embedding dimension: {self.embedding_dim}")
        return self
    
    def search_knowledge(self, query, collection_name="offerings", n_results=5):
        """Search across vector collections using TF-IDF embeddings"""
        try:
            collection = self.vector_store.get_collection(collection_name)
            
            if collection.count() == 0:
                print(f"Collection {collection_name} is empty")
                return []
            
            # Get embeddings for query
            query_embedding = self.embedder.transform(query)
            
            # Search in vector store
            results = self.vector_store.search(query_embedding, collection_name, n_results)
            
            # Format results
            formatted_results = []
            if results["documents"]:
                for i, (doc, meta, dist) in enumerate(zip(
                    results["documents"][0],
                    results["metadatas"][0],
                    results["distances"][0]
                )):
                    # Convert cosine distance to similarity score (0-1)
                    score = 1 - dist if dist <= 1 else 0
                    formatted_results.append({
                        "rank": i + 1,
                        "content": doc[:500] + "..." if len(doc) > 500 else doc,
                        "score": round(score, 3),
                        "source": meta.get("source", "Unknown"),
                        "type": meta.get("type", "document"),
                        "category": meta.get("category", "General")
                    })
            
            return formatted_results
        except Exception as e:
            print(f"Search error: {e}")
            return []
    
    def add_to_knowledge(self, text, doc_type="offering", collection_name="offerings"):
        """Add text to vector database using TF-IDF embeddings"""
        if not text or not isinstance(text, str) or not text.strip():
            return "⚠ Please enter valid text."
        
        from core.security import SecurityGuard
        guard = SecurityGuard()
        is_valid, message = guard.sanitize_text(text)
        if not is_valid:
            return f"❌ {message}"
        
        try:
            # Create TF-IDF embedding
            embedding = self.embedder.transform(text)
            
            # Verify embedding dimension
            if len(embedding) != self.embedding_dim:
                print(f"Warning: Embedding dimension mismatch. Got {len(embedding)}, expected {self.embedding_dim}")
                # Pad if needed
                if len(embedding) < self.embedding_dim:
                    embedding = embedding + [0] * (self.embedding_dim - len(embedding))
                else:
                    embedding = embedding[:self.embedding_dim]
            
            # Prepare metadata
            from datetime import datetime
            metadata = {
                "source": "manual_input",
                "type": doc_type,
                "category": doc_type,
                "timestamp": datetime.now().isoformat()
            }
            
            # Add to vector store with embedding
            collection = self.vector_store.get_collection(collection_name)
            doc_id = f"{collection_name}_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            collection.add(
                documents=[text],
                embeddings=[embedding],
                metadatas=[metadata],
                ids=[doc_id]
            )
            
            print(f"Added document to {collection_name}, ID: {doc_id}, Dim: {len(embedding)}")
            
            return f"✅ Added to {collection_name} knowledge base."
        except Exception as e:
            return f"❌ Error: {str(e)}"