# core/vector_store.py
from chromadb import PersistentClient
from config.settings import settings

class VectorStore:
    def __init__(self):
        self.client = PersistentClient(path=settings.VECTORDB_PATH)
        self.collections = {}
        
    def initialize_collections(self, embedding_dim):
        """Initialize all collections with correct dimensions"""
        for key, name in settings.COLLECTIONS.items():
            try:
                collection = self.client.get_collection(name)
                metadata = collection.metadata or {}
                current_dim = metadata.get("embedding_dim", 0)
                
                if current_dim != embedding_dim:
                    print(f"Warning: Collection '{name}' has dimension {current_dim}, expected {embedding_dim}")
                    print(f"Deleting and recreating collection '{name}'...")
                    self.client.delete_collection(name)
                    collection = self.client.create_collection(
                        name=name,
                        metadata={
                            "description": f"Sales EVA - {key.replace('_', ' ').title()}",
                            "embedding_model": "TF-IDF",
                            "embedding_dim": embedding_dim,
                            "max_features": embedding_dim
                        }
                    )
                    print(f"Recreated collection '{name}' with dimension {embedding_dim}")
                else:
                    print(f"Collection '{name}' exists with correct dimension {embedding_dim}")
                    
                self.collections[key] = collection
                    
            except:
                # Create collection if it doesn't exist
                collection = self.client.create_collection(
                    name=name,
                    metadata={
                        "description": f"Sales EVA - {key.replace('_', ' ').title()}",
                        "embedding_model": "TF-IDF",
                        "embedding_dim": embedding_dim,
                        "max_features": embedding_dim
                    }
                )
                self.collections[key] = collection
                print(f"Created collection '{name}' with dimension {embedding_dim}")
    
    def get_collection(self, collection_name):
        """Get collection by name"""
        return self.collections.get(collection_name)
    
    def add_document(self, text, metadata, collection_name="offerings"):
        """Add document to collection"""
        collection = self.get_collection(collection_name)
        if not collection:
            raise ValueError(f"Collection {collection_name} not found")
        
        # Generate ID
        from datetime import datetime
        doc_id = f"{collection_name}_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
        
        # Add to collection
        collection.add(
            documents=[text],
            metadatas=[metadata],
            ids=[doc_id]
        )
        
        return doc_id
    
    def search(self, query_embedding, collection_name="offerings", n_results=5):
        """Search in collection"""
        collection = self.get_collection(collection_name)
        if not collection:
            return []
        
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            include=["documents", "metadatas", "distances"]
        )
        
        return results