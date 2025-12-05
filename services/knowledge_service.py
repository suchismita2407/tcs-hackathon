# services/knowledge_service.py
from datetime import datetime

class KnowledgeService:
    def __init__(self, rag_engine):
        self.rag_engine = rag_engine
    
    def load_sample_data(self):
        """Load sample sales data into vector DB"""
        sample_offerings = [
            {
                "text": "TCS Generative AI Enterprise Suite: Comprehensive platform for building, deploying and managing GenAI applications. Key features: Pre-built models for customer service, document processing, and code generation. ROI: 30-40% efficiency improvement.",
                "type": "offering",
                "category": "AI/ML"
            },
            {
                "text": "Cloud Migration Accelerator: Automated tools and frameworks for migrating legacy systems to AWS/Azure/GCP. Includes assessment, planning, execution, and optimization modules. Typical implementation: 12-16 weeks.",
                "type": "offering",
                "category": "Cloud"
            },
            {
                "text": "TCS Intelligent Contact Center: AI-powered customer service platform with omnichannel support, sentiment analysis, and automated ticketing. Success case: Reduced handling time by 45% for retail client.",
                "type": "offering",
                "category": "Customer Experience"
            }
        ]
        
        sample_stories = [
            {
                "text": "TCS helped a major European bank implement AI-powered fraud detection, reducing false positives by 60% and saving €2M annually in fraud prevention.",
                "type": "success_story",
                "industry": "Banking"
            },
            {
                "text": "For a global retailer, TCS deployed cloud-based inventory management system, improving stock accuracy to 99.5% and reducing carrying costs by 25%.",
                "type": "success_story",
                "industry": "Retail"
            }
        ]
        
        added_count = 0
        
        # Add to vector DB
        for item in sample_offerings:
            try:
                result = self.rag_engine.add_to_knowledge(item["text"], "offering", "offerings")
                if "✅" in result:
                    added_count += 1
            except Exception as e:
                print(f"Error adding sample offering: {e}")
        
        for item in sample_stories:
            try:
                result = self.rag_engine.add_to_knowledge(item["text"], "success_story", "success_stories")
                if "✅" in result:
                    added_count += 1
            except Exception as e:
                print(f"Error adding sample story: {e}")
        
        return f"✅ Loaded {added_count} sample documents successfully!"
    
    def save_opportunity(self, description):
        """Save opportunity to knowledge base"""
        if not description.strip():
            return "Please enter opportunity details first"
        
        try:
            result = self.rag_engine.add_to_knowledge(description, "opportunity", "opportunities")
            return result
        except Exception as e:
            return f"❌ Error saving: {str(e)}"