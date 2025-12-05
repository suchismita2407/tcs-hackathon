#app.py
from flask import Flask, request, jsonify, session
from flask_cors import CORS
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
import sqlite3
from database import create_tables, add_user, validate_user, add_opportunity, get_opportunities
import os

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "sales-eva-secret-key-2024")
CORS(app, supports_credentials=True)

# Flask-Login setup
login_manager = LoginManager()
login_manager.init_app(app)

class User(UserMixin):
    def __init__(self, user_data):
        self.id = user_data['id']
        self.username = user_data['username']
        self.role = user_data['role']

@login_manager.user_loader
def load_user(user_id):
    conn = sqlite3.connect("sales_eva.db")
    cur = conn.cursor()
    cur.execute("SELECT id, username, role FROM users WHERE id=?", (user_id,))
    result = cur.fetchone()
    conn.close()
    
    if result:
        return User({"id": result[0], "username": result[1], "role": result[2]})
    return None

# Initialize database
create_tables()

@app.route("/")
def home():
    return jsonify({"status": "ok", "service": "Sales EVA API"})

@app.route("/register", methods=["POST"])
def register():
    data = request.json
    username = data.get("username")
    password = data.get("password")
    role = data.get("role", "sales")
    
    if not username or not password:
        return jsonify({"error": "Username and password required"}), 400
    
    # Convert role to lowercase and validate
    role = role.lower()
    if role not in ['sales', 'expert', 'admin']:
        return jsonify({"error": "Invalid role. Use: sales, expert, or admin"}), 400
    
    if add_user(username, password, role):
        return jsonify({"message": "User registered successfully"}), 201
    else:
        return jsonify({"error": "Username already exists"}), 409

@app.route("/login", methods=["POST"])
def login():
    data = request.json
    username = data.get("username")
    password = data.get("password")
    
    user_data = validate_user(username, password)
    
    if user_data:
        user = User(user_data)
        login_user(user)
        session['user_role'] = user.role
        return jsonify({
            "message": "Login successful",
            "user": {
                "id": user.id,
                "username": user.username,
                "role": user.role
            }
        })
    else:
        return jsonify({"error": "Invalid credentials"}), 401

@app.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    session.clear()
    return jsonify({"message": "Logged out successfully"})

@app.route("/profile", methods=["GET"])
@login_required
def profile():
    return jsonify({
        "id": current_user.id,
        "username": current_user.username,
        "role": current_user.role
    })

@app.route("/opportunities", methods=["GET", "POST"])
@login_required
def opportunities():
    if request.method == "GET":
        opps = get_opportunities()
        return jsonify({"opportunities": opps})
    
    elif request.method == "POST":
        data = request.json
        title = data.get("title")
        description = data.get("description")
        client_name = data.get("client_name")
        value = data.get("value", 0)
        
        if not all([title, description, client_name]):
            return jsonify({"error": "Missing required fields"}), 400
        
        if add_opportunity(title, description, client_name, value, current_user.username):
            return jsonify({"message": "Opportunity added successfully"}), 201
        else:
            return jsonify({"error": "Failed to add opportunity"}), 500

@app.route("/api/rag/search", methods=["POST"])
@login_required
def rag_search():
    """Endpoint for RAG search (to be integrated with dashboard)"""
    data = request.json
    query = data.get("query", "")
    
    # This will be enhanced with actual RAG logic
    return jsonify({
        "query": query,
        "results": [
            {
                "title": "Sample Offering 1",
                "content": "This is a sample offering matching your query",
                "score": 0.85,
                "type": "offering"
            }
        ]
    })

if __name__ == "__main__":
    # Create default users for demo
    default_users = [
        ("sales1", "demo123", "sales"),
        ("expert1", "demo123", "expert"),
        ("admin", "demo123", "admin")
    ]
    
    for username, password, role in default_users:
        add_user(username, password, role)
    
    print("Sales EVA API starting...")
    print("Default users created:")
    print("  sales1/demo123 (Sales role)")
    print("  expert1/demo123 (Expert role)")
    print("  admin/demo123 (Admin role)")
    
    app.run(debug=True, port=5000)