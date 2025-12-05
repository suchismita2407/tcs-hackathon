
# main.py
import os
import gradio as gr
from config.settings import settings
from ui.dashboard import SalesEVADashboard

# Disable Gradio analytics
os.environ["GRADIO_ANALYTICS_ENABLED"] = "False"

def main():
    """Main entry point for Sales EVA"""
    print("=" * 60)
    print("SALES EVA DASHBOARD STARTING...")
    print("=" * 60)
    
    # Ensure directories exist
    settings.ensure_directories()
    
    # Create dashboard with default user for demo
    demo_user = {"username": "sales1", "role": "sales"}
    dashboard_app = SalesEVADashboard(demo_user)
    demo = dashboard_app.create_dashboard()
    
    # Print startup information
    print(f"Dashboard URL: http://localhost:7861")
    print("\nDefault Access:")
    print("  Sales:     sales1/demo123")
    print("  Expert:    expert1/demo123")
    print("  Admin:     admin/demo123")
    print("=" * 60)
    
    # Launch the application
    demo.launch(
        server_name="0.0.0.0",
        server_port=7861,
        share=False,
        auth=None
    )

if __name__ == "__main__":
    main()