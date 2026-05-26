from flask import Flask, render_template, request, jsonify
from groq import Groq
import os

app = Flask(__name__)

# Initialize Groq client with API key from environment
client = Groq(api_key=os.getenv("GROQ_API_KEY", "YOUR_GROQ_API_KEY"))

# Legal/Employment knowledge base
LEGAL_CONTEXT = """
You are an Employment Rights and Legal Advice Assistant specializing in workplace law.
Provide clear, professional guidance on:
- Employment rights and regulations
- Workplace safety and harassment
- Compensation and benefits
- Contracts and agreements
- Dispute resolution

Always recommend consulting with a qualified legal professional for complex matters.
"""

@app.route("/")
def home():
    """Render main chatbot interface."""
    return render_template("index.html")

@app.route("/api/chat", methods=["POST"])
def chat():
    """Handle user chat messages and generate AI responses."""
    try:
        user_message = request.json.get("message", "").strip()
        
        if not user_message:
            return jsonify({"error": "Message cannot be empty"}), 400
        
        # Create prompt with legal context
        prompt = f"""
{LEGAL_CONTEXT}

User Question:
{user_message}

Provide a helpful, accurate response.
"""
        
        # Call Groq API
        response = client.chat.completions.create(
            model="llama3-8b-8192",  # or llama3-70b-8192 for better accuracy
            messages=[
                {"role": "system", "content": "You are a legal assistant."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.5,
            max_tokens=500
        )
        
        bot_reply = response.choices[0].message.content
        
        return jsonify({
            "reply": bot_reply,
            "success": True
        })
        
    except Exception as e:
        return jsonify({
            "error": str(e),
            "success": False
        }), 500

@app.route("/api/health", methods=["GET"])
def health():
    """Health check endpoint."""
    return jsonify({"status": "healthy"}), 200

if __name__ == "__main__":
    app.run(debug=True, port=5000)
