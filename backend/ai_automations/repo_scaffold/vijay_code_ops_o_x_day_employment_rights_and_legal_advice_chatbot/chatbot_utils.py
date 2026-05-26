"""Chatbot utility functions for prompt management and response handling."""

def create_legal_prompt(user_question: str, context_type: str = "general") -> str:
    """Create a structured prompt for legal questions."""
    contexts = {
        "employment": "Focus on employment law and workplace rights.",
        "wages": "Focus on compensation, wages, and benefits.",
        "safety": "Focus on workplace safety and harassment prevention.",
        "contracts": "Focus on employment contracts and agreements.",
        "termination": "Focus on termination procedures and severance."
    }
    
    context = contexts.get(context_type, contexts["general"])
    
    return f"""
You are an employment law specialist.
{context}

Question: {user_question}

Provide a clear, actionable response. If specialized legal advice is needed, recommend consulting an attorney.
"""

def format_chatbot_response(raw_response: str) -> dict:
    """Format LLM response for frontend display."""
    return {
        "message": raw_response.strip(),
        "timestamp": __import__("datetime").datetime.now().isoformat(),
        "sources": []  # Can be extended to cite sources
    }

def is_legal_question(text: str) -> bool:
    """Detect if message is likely a legal/employment question."""
    legal_keywords = [
        "legal", "law", "contract", "rights", "employment",
        "wage", "salary", "termination", "harassment", "safety"
    ]
    return any(keyword in text.lower() for keyword in legal_keywords)

class ConversationHistory:
    """Manage conversation context for multi-turn dialogs."""
    
    def __init__(self, max_messages: int = 10):
        self.messages = []
        self.max_messages = max_messages
    
    def add_message(self, role: str, content: str):
        """Add message to history."""
        self.messages.append({"role": role, "content": content})
        if len(self.messages) > self.max_messages:
            self.messages.pop(0)
    
    def get_messages(self):
        """Get conversation history."""
        return self.messages
    
    def clear(self):
        """Clear conversation history."""
        self.messages = []
