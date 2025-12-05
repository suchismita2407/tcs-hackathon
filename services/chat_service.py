# services/chat_service.py
import ollama
from core.rag_engine import RAGEngine
from core.security import SecurityGuard
from config.settings import settings

class ChatService:
    def __init__(self, rag_engine):
        self.rag_engine = rag_engine
        self.security = SecurityGuard()
    
    def process_message(self, message, history=None):
        """Process chat message and return response - UPDATED for Gradio 6.x"""
        # Check if message is valid
        if not message or not isinstance(message, str) or not message.strip():
            # Return empty string for empty message
            return ""
        
        # Check if vector DB has data
        try:
            collection = self.rag_engine.vector_store.get_collection("offerings")
            if collection.count() == 0:
                return "⚠ Knowledge base is empty. Please add offerings first."
        except Exception as e:
            print(f"Error checking collection: {e}")
        
        # Get response from chatbot
        response = self._get_chat_response(message)
        
        return response
    
    def process_message_with_history(self, message, history):
        """Alternative method that processes message with full history for dashboard"""
        if not message or not isinstance(message, str) or not message.strip():
            return history
        
        # Get response from chatbot
        response = self._get_chat_response(message)
        
        # Create new history with proper Gradio 6.x format
        if isinstance(history, list):
            # If history is in Gradio 6.x format
            new_history = history + [
                {"role": "user", "content": message},
                {"role": "assistant", "content": response}
            ]
        else:
            # Fallback format
            new_history = [
                {"role": "assistant", "content": "Hello! I'm Sales EVA, your virtual sales advisor. How can I help you today?"},
                {"role": "user", "content": message},
                {"role": "assistant", "content": response}
            ]
        
        return new_history
    
    def _get_chat_response(self, message):
        """Get response for a single message"""
        # Search for relevant context using TF-IDF
        context = self._get_context(message)
        
        # Build prompt with sales context
        prompt = self._build_prompt(message, context)
        
        # Get LLM response
        return self._get_llm_response(prompt, context, message)
    
    def _get_context(self, message):
        """Get relevant context from knowledge base"""
        context = ""
        message_lower = message.lower()
        
        # Simple keyword-based routing
        if any(keyword in message_lower for keyword in ["offering", "solution", "product", "service"]):
            results = self.rag_engine.search_knowledge(message, "offerings", n_results=2)
            if results:
                context = "**Relevant Offerings:**\n" + "\n".join([f"- {r['content'][:200]}" for r in results])
        
        elif any(keyword in message_lower for keyword in ["case study", "success story", "example", "customer story"]):
            results = self.rag_engine.search_knowledge(message, "success_stories", n_results=2)
            if results:
                context = "**Success Stories:**\n" + "\n".join([f"- {r['content'][:200]}" for r in results])
        
        elif any(keyword in message_lower for keyword in ["opportunity", "client", "deal", "proposal", "pitch"]):
            results = self.rag_engine.search_knowledge(message, "offerings", n_results=3)
            if results:
                context = "**Potential Solutions:**\n" + "\n".join([f"- {r['content'][:150]}" for r in results])
        
        return context
    
    def _build_prompt(self, message, context):
        """Build prompt for LLM"""
        if context:
            prompt = f"""You are Sales EVA, a virtual sales advisor for TCS.
Your role is to help sales teams with offerings, solutions, and client conversations.

Context from knowledge base:
{context}

User Question: {message}

As a sales advisor, provide:
1. Relevant offerings/solutions if applicable
2. Brief, actionable advice
3. Ask clarifying questions if needed
4. Reference specific success stories if relevant

Answer in a professional, helpful tone:"""
        else:
            prompt = f"""You are Sales EVA, a virtual sales advisor for TCS.
Your role is to help sales teams with offerings, solutions, and client conversations.

User Question: {message}

As a sales advisor, provide:
1. Relevant offerings/solutions if applicable
2. Brief, actionable advice
3. Ask clarifying questions if needed
4. Reference specific success stories if relevant

Answer in a professional, helpful tone:"""
        
        return prompt
    
    def _get_llm_response(self, prompt, context, original_message):
        """Get response from LLM"""
        try:
            # Try Ollama first
            ollama_response = ollama.generate(model=settings.OLLAMA_MODEL, prompt=prompt)
            answer = self.security.mask_pii(ollama_response["response"])
        except Exception as e:
            # Fallback response
            print(f"Ollama error: {e}")
            if context:
                answer = f"Based on our knowledge base:\n\n{context}\n\nI recommend discussing these options with the client. Would you like more details on any of these?"
            else:
                # Simple fallback responses
                message_lower = original_message.lower()
                if any(word in message_lower for word in ["hello", "hi", "hey", "greetings"]):
                    answer = "Hello! I'm Sales EVA, your virtual sales advisor. How can I help you with offerings, solutions, or client opportunities today?"
                elif "help" in message_lower:
                    answer = "I can help you with:\n1. Finding relevant offerings/solutions\n2. Searching success stories/case studies\n3. Analyzing client opportunities\n4. Preparing sales pitches\n\nWhat would you like assistance with?"
                else:
                    answer = f"I understand you're asking about: '{original_message}'. As your sales advisor, I recommend checking our offerings database for relevant solutions. Would you like me to search for specific offerings or case studies?"
        
        return answer