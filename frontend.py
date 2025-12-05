#frontend.py
import gradio as gr
import requests
import json

API_URL = "http://127.0.0.1:5000"
DASHBOARD_URL = "http://127.0.0.1:7861"

def login_action(username, password):
    """Enhanced login with Flask session"""
    if not username or not password:
        return "⚠ Please enter both username and password.", None, None
    
    try:
        response = requests.post(
            f"{API_URL}/login",
            json={"username": username, "password": password},
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            user_data = response.json().get("user", {})
            welcome_msg = f"✅ Welcome {user_data.get('username', 'User')}!"
            
            # Redirect to dashboard
            redirect_html = f"""
            <div style='text-align: center; padding: 20px;'>
                <h3>{welcome_msg}</h3>
                <p>Role: {user_data.get('role', 'sales').upper()}</p>
                <a href='{DASHBOARD_URL}' target='_blank'>
                    <button style='padding: 10px 20px; background: #4CAF50; color: white; border: none; border-radius: 5px; cursor: pointer;'>
                        🚀 Launch Sales EVA Dashboard
                    </button>
                </a>
            </div>
            """
            return welcome_msg, redirect_html, user_data
        else:
            return "❌ Invalid username or password.", None, None
            
    except requests.exceptions.ConnectionError:
        return "❌ Backend API not running. Please start Flask server.", None, None

def register_action(username, password, role):
    """Enhanced registration"""
    if not username or not password:
        return "⚠ Please enter both fields."
    
    # Convert role to lowercase to match database validation
    role_lower = role.lower()  # Convert "Sales" to "sales"
    
    try:
        response = requests.post(
            f"{API_URL}/register",
            json={"username": username, "password": password, "role": role_lower}
        )

        if response.status_code == 201:
            return "✅ Registration Successful! You can now login."
        else:
            error_data = response.json()
            error_msg = error_data.get("error", "Registration failed")
            return f"⚠ {error_msg}"

    except requests.exceptions.ConnectionError:
        return "❌ Backend API not running."
    except Exception as e:
        return f"❌ Error: {str(e)}"

with gr.Blocks(title="Sales EVA Login") as demo:
    gr.Markdown("# 🚀 Sales EVA - Virtual Sales Advisor")
    gr.Markdown("### AI-powered platform for sales teams and experts")
    
    with gr.Tabs():
        with gr.Tab("🔐 Login"):
            with gr.Row():
                with gr.Column(scale=1):
                    gr.Image(value="https://images.unsplash.com/photo-1552664730-d307ca884978?w=400", height=200)
                
                with gr.Column(scale=2):
                    user = gr.Textbox(label="Username", placeholder="Enter your username")
                    pw = gr.Textbox(label="Password", type="password", placeholder="Enter password")
                    btn = gr.Button("Login", variant="primary", size="lg")
                    
                    gr.Markdown("**Demo Credentials:**")
                    gr.Markdown("- Sales: `sales1` / `demo123`")
                    gr.Markdown("- Expert: `expert1` / `demo123`")
                    gr.Markdown("- Admin: `admin` / `demo123`")
            
            status = gr.Markdown("")
            redirect_display = gr.HTML("")
            user_info = gr.JSON(visible=False)
            
            btn.click(
                login_action,
                inputs=[user, pw],
                outputs=[status, redirect_display, user_info]
            )
        
        with gr.Tab("📝 Register"):
            with gr.Row():
                with gr.Column():
                    reg_u = gr.Textbox(label="Username", placeholder="Choose a username")
                    reg_p = gr.Textbox(label="Password", type="password", placeholder="Create password")
                    reg_role = gr.Radio(
                        choices=["Sales", "Expert", "Admin"],
                        value="Sales",
                        label="Role"
                    )
                    reg_btn = gr.Button("Register", variant="primary")
                    reg_status = gr.Markdown("")
            
            reg_btn.click(
                register_action,
                inputs=[reg_u, reg_p, reg_role],
                outputs=[reg_status]
            )
    
    # Footer
    gr.Markdown("---")
    gr.Markdown("### Powered by AI • Secure • Enterprise Ready")

if __name__ == "__main__":
    print("Sales EVA Login Portal starting...")
    print("URL: http://localhost:7860")
    print("\nMake sure Flask backend is running on port 5000")
    print("Command: python app.py")
    
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False
    )