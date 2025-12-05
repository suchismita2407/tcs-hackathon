# ui/dashboard.py
# ui/dashboard.py
import gradio as gr
import pandas as pd
import json
from datetime import datetime
from config.settings import settings
from core.rag_engine import RAGEngine
from services.chat_service import ChatService
from services.analysis_service import AnalysisService
from services.knowledge_service import KnowledgeService

class SalesEVADashboard:
    def __init__(self, user_info=None):
        self.user_info = user_info or {"username": "Guest", "role": "sales"}
        self.username = self.user_info.get("username", "Guest")
        self.user_role = self.user_info.get("role", "sales")
        
        # Initialize services
        self.rag_engine = RAGEngine().initialize()
        self.chat_service = ChatService(self.rag_engine)
        self.analysis_service = AnalysisService(self.rag_engine)
        self.knowledge_service = KnowledgeService(self.rag_engine)
        
        # Load sample data
        self.sample_result = self.knowledge_service.load_sample_data()
    
    def create_dashboard(self):
        """Create the main dashboard UI"""
        with gr.Blocks(title=f"Sales EVA - Welcome {self.username}") as dashboard:
            # Header
            gr.Markdown(self._create_header())
            
            # Main tabs
            with gr.Tabs():
                self._create_chat_tab()
                self._create_opportunity_analyzer_tab()
                self._create_gap_analysis_tab()  # Add GAP analysis tab
                self._create_search_tab()
                
                if self.user_role in ["expert", "admin"]:
                    self._create_expert_tools_tab()
                
                self._create_dashboard_tab()
            
            # Footer
            gr.Markdown("---")
            gr.Markdown("### Sales EVA v1.0 | TF-IDF Vector Search | © 2024")
        
        return dashboard
    
    def _create_header(self):
        """Create dashboard header"""
        return f"""
        <div style="text-align: center;">
            <h1>🚀 Sales EVA - Virtual Sales Advisor</h1>
            <h3>Welcome, {self.username} ({self.user_role.upper()})</h3>
            <p><i>Powered by TF-IDF Vector Search & Ollama</i></p>
        </div>
        """
    
    def _create_chat_tab(self):
        """Create chat assistant tab - updated for Gradio 6.x"""
        with gr.TabItem("💬 Sales Assistant"):
            with gr.Row():
                with gr.Column(scale=3):
                    # Chatbot for Gradio 6.x - using the correct format
                    chatbot = gr.Chatbot(
                        value=[
                            {"role": "assistant", "content": "Hello! I'm Sales EVA, your virtual sales advisor. How can I help you today?"}
                        ],
                        height=500
                    )
                    
                    msg = gr.Textbox(
                        placeholder="Ask about offerings, paste opportunity details, or search for case studies...",
                        show_label=False,
                        container=False
                    )
                    
                    send_btn = gr.Button("Send", variant="primary")
                    
                    # Chat handler function for Gradio 6.x
                    def respond(message, chat_history):
                        """Handle user message"""
                        if not message or not message.strip():
                            return chat_history
                        
                        # Add user message
                        chat_history.append({"role": "user", "content": message})
                        
                        # Get response from chat service
                        try:
                            bot_response = self.chat_service.process_message(message, chat_history)
                            if not bot_response:
                                bot_response = f"I received your message: '{message}'. Let me search our knowledge base for relevant information."
                        except Exception as e:
                            print(f"Chat service error: {e}")
                            bot_response = f"I received your message: '{message}'. I'll help you find relevant information. (Error: {str(e)})"
                        
                        # Add assistant response
                        chat_history.append({"role": "assistant", "content": bot_response})
                        
                        return chat_history
                    
                    # Connect the submit event
                    msg.submit(
                        fn=respond,
                        inputs=[msg, chatbot],
                        outputs=[chatbot]
                    ).then(
                        fn=lambda: "",  # Clear the textbox
                        inputs=[],
                        outputs=[msg]
                    )
                    
                    send_btn.click(
                        fn=respond,
                        inputs=[msg, chatbot],
                        outputs=[chatbot]
                    ).then(
                        fn=lambda: "",
                        inputs=[],
                        outputs=[msg]
                    )
                    
                    # Clear chat button
                    clear_btn = gr.Button("Clear Chat", variant="secondary")
                    
                    def clear_chat():
                        """Clear chat history"""
                        return [
                            {"role": "assistant", "content": "Hello! I'm Sales EVA, your virtual sales advisor. How can I help you today?"}
                        ]
                    
                    clear_btn.click(
                        fn=clear_chat,
                        inputs=[],
                        outputs=[chatbot]
                    )
                    
                with gr.Column(scale=1):
                    gr.Markdown("### Quick Actions")
                    gr.Markdown("**Try asking:**")
                    gr.Markdown("- 'What AI offerings do we have?'")
                    gr.Markdown("- 'Find case studies for banking'")
                    gr.Markdown("- 'Help me with a cloud migration opportunity'")
                    gr.Markdown("- 'Hello' or 'Hi' to start conversation")
                    
                    gr.Markdown("### System Status")
                    gr.Markdown(f"- **TF-IDF Dimension**: {self.rag_engine.embedding_dim}")
                    gr.Markdown(f"- **Knowledge Base**: Ready")
                    gr.Markdown(f"- **Chat Service**: Active")
    
    def _create_opportunity_analyzer_tab(self):
        """Create opportunity analyzer tab"""
        with gr.TabItem("📊 Opportunity Analyzer"):
            with gr.Row():
                with gr.Column(scale=2):
                    opportunity_input = gr.Textbox(
                        label="Opportunity Description",
                        placeholder="Paste opportunity details here...",
                        lines=8
                    )
                    with gr.Row():
                        analyze_btn = gr.Button("🔍 Analyze Opportunity", variant="primary")
                        save_btn = gr.Button("💾 Save Opportunity", variant="secondary")
                    
                    def save_opportunity(desc):
                        if not desc.strip():
                            return "Please enter opportunity details first"
                        return self.knowledge_service.save_opportunity(desc)
                    
                    save_status = gr.Textbox(label="Save Status", interactive=False)
                    save_btn.click(save_opportunity, opportunity_input, save_status)
                    
                with gr.Column(scale=2):
                    analysis_output = gr.Markdown("## Analysis Results will appear here")
                    results_display = gr.JSON(label="Matching Offerings", visible=False)
            
            analyze_btn.click(
                self.analysis_service.analyze_opportunity,
                inputs=[opportunity_input],
                outputs=[analysis_output, results_display]
            )
    
    def _create_gap_analysis_tab(self):
        """Create GAP analysis tab"""
        with gr.TabItem("🔍 GAP Analysis"):
            gr.Markdown("""
            ## 🔍 GAP Analysis Tool
            *Identify gaps between client requirements and our offerings*
            
            **How it works:**
            1. Paste client requirements or RFP details
            2. System extracts key requirements automatically
            3. Matches requirements against existing offerings
            4. Identifies gaps and provides recommendations
            """)
            
            with gr.Row():
                with gr.Column(scale=2):
                    gap_input = gr.Textbox(
                        label="Client Requirements / Opportunity",
                        placeholder="Paste detailed requirements, RFP, or opportunity description...",
                        lines=10
                    )
                    
                    with gr.Row():
                        analyze_gap_btn = gr.Button("🔍 Analyze Gaps", variant="primary", size="lg")
                        clear_gap_btn = gr.Button("🗑️ Clear", variant="secondary")
                
                with gr.Column(scale=1):
                    gr.Markdown("### 📊 Quick Stats")
                    gap_stats = gr.Markdown("**Submit requirements to see analysis**")
            
            # Results section
            with gr.Row():
                with gr.Column(scale=2):
                    gap_summary = gr.Markdown("## GAP Analysis Results will appear here")
                
                with gr.Column(scale=1):
                    gap_metrics = gr.JSON(label="📈 GAP Metrics", visible=True)
            
            # Detailed sections - Fixed Dataframe initialization (removed height parameter)
            with gr.Accordion("📋 Detailed Requirements Analysis", open=False):
                requirements_df = gr.Dataframe(
                    label="Identified Requirements",
                    headers=["Requirement", "Category", "Priority"],
                    wrap=True
                )
            
            with gr.Accordion("✅ Matched Offerings", open=False):
                matches_df = gr.Dataframe(
                    label="Offerings Matching Requirements",
                    headers=["Requirement", "Matched Offering", "Score", "Category"],
                    wrap=True
                )
            
            with gr.Accordion("⚠️ Identified Gaps", open=False):
                gaps_df = gr.Dataframe(
                    label="Requirements Without Matches",
                    headers=["Gap", "Category", "Priority", "Action Required"],
                    wrap=True
                )
            
            # Button handlers
            def perform_gap_analysis(requirements):
                if not requirements.strip():
                    return (
                        "**Please enter requirements for GAP analysis**",
                        {"error": "No input provided"},
                        pd.DataFrame(columns=["Requirement", "Category", "Priority"]),
                        pd.DataFrame(columns=["Requirement", "Matched Offering", "Score", "Category"]),
                        pd.DataFrame(columns=["Gap", "Category", "Priority", "Action Required"]),
                        "**No analysis performed**"
                    )
                
                try:
                    # Get gap analysis
                    gap_results = self.analysis_service.get_gap_analysis(requirements)
                    
                    if "error" in gap_results:
                        error_msg = f"**Error:** {gap_results['error']}"
                        return error_msg, {}, pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), "**Analysis failed**"
                    
                    # Format summary
                    summary = f"""
                    ## 🔍 GAP Analysis Report
                    
                    **Overall Assessment:** {gap_results['summary']}
                    
                    **📊 Key Metrics:**
                    - Total Requirements Identified: {gap_results['metrics']['total_requirements']}
                    - Matched Offerings: {gap_results['metrics']['matched_count']}
                    - Gaps Found: {gap_results['metrics']['gap_count']}
                    - Coverage: {gap_results['metrics']['coverage_percentage']}%
                    
                    **🎯 Top Recommendations:**
                    """
                    
                    for i, rec in enumerate(gap_results['recommendations'][:3], 1):
                        summary += f"\n{i}. {rec}"
                    
                    # Prepare dataframes
                    req_data = []
                    for req in gap_results.get('requirements_identified', [])[:10]:
                        req_data.append([
                            req['text'][:100] + "..." if len(req['text']) > 100 else req['text'],
                            req.get('category', 'General'),
                            req.get('priority', 'medium').title()
                        ])
                    
                    match_data = []
                    for match in gap_results.get('matched_offerings', [])[:10]:
                        match_data.append([
                            match['requirement'][:80] + "..." if len(match['requirement']) > 80 else match['requirement'],
                            match['matched_offering'][:120] + "..." if len(match['matched_offering']) > 120 else match['matched_offering'],
                            f"{match['match_score']:.2f}",
                            match.get('category', 'General')
                        ])
                    
                    gap_data = []
                    for gap in gap_results.get('missing_requirements', [])[:10]:
                        gap_data.append([
                            gap['requirement'][:100] + "..." if len(gap['requirement']) > 100 else gap['requirement'],
                            gap.get('category', 'General'),
                            gap.get('priority', 'medium').title(),
                            "Develop new offering" if gap.get('priority') == 'high' else "Consider customization"
                        ])
                    
                    # Generate stats text
                    stats_text = f"""
                    **Requirements:** {gap_results['metrics']['total_requirements']}
                    **Coverage:** {gap_results['metrics']['coverage_percentage']}%
                    **Gaps:** {gap_results['metrics']['gap_count']}
                    **Matches:** {gap_results['metrics']['matched_count']}
                    """
                    
                    return (
                        summary,
                        gap_results['metrics'],
                        pd.DataFrame(req_data, columns=["Requirement", "Category", "Priority"]),
                        pd.DataFrame(match_data, columns=["Requirement", "Matched Offering", "Score", "Category"]),
                        pd.DataFrame(gap_data, columns=["Gap", "Category", "Priority", "Action Required"]),
                        stats_text
                    )
                    
                except Exception as e:
                    error_msg = f"**Error in GAP analysis:** {str(e)}"
                    print(f"GAP Analysis Error: {e}")
                    return error_msg, {}, pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), "**Analysis failed**"
            
            def clear_gap_analysis():
                """Clear all GAP analysis fields"""
                return (
                    "## GAP Analysis Results will appear here",
                    {},
                    pd.DataFrame(columns=["Requirement", "Category", "Priority"]),
                    pd.DataFrame(columns=["Requirement", "Matched Offering", "Score", "Category"]),
                    pd.DataFrame(columns=["Gap", "Category", "Priority", "Action Required"]),
                    "**Submit requirements to see analysis**"
                )
            
            # Connect buttons
            analyze_gap_btn.click(
                fn=perform_gap_analysis,
                inputs=[gap_input],
                outputs=[gap_summary, gap_metrics, requirements_df, matches_df, gaps_df, gap_stats]
            )
            
            clear_gap_btn.click(
                fn=clear_gap_analysis,
                inputs=[],
                outputs=[gap_summary, gap_metrics, requirements_df, matches_df, gaps_df, gap_stats]
            )
    
    def _create_search_tab(self):
        """Create knowledge base search tab"""
        with gr.TabItem("🔍 Search Knowledge Base"):
            with gr.Row():
                search_query = gr.Textbox(
                    label="Search Query",
                    placeholder="Search offerings, solutions, case studies...",
                    scale=4
                )
                search_type = gr.Radio(
                    choices=["Offerings", "Success Stories", "All"],
                    value="Offerings",
                    label="Search In"
                )
                search_btn = gr.Button("🔎 Search", variant="primary")
            
            search_results = gr.Dataframe(
                headers=["Rank", "Score", "Type", "Content"],
                datatype=["number", "number", "str", "str"],
                wrap=True
            )
            
            def perform_search(query, search_type):
                if not query.strip():
                    return pd.DataFrame()
                
                collection_map = {
                    "Offerings": "offerings",
                    "Success Stories": "success_stories",
                    "All": "offerings"
                }
                
                results = self.rag_engine.search_knowledge(query, collection_map[search_type], 5)
                
                df_data = []
                for r in results:
                    df_data.append([
                        r["rank"],
                        r["score"],
                        r.get("category", r["type"]),
                        r["content"][:200] + "..."
                    ])
                
                return pd.DataFrame(df_data, columns=["Rank", "Score", "Category", "Content"])
            
            search_btn.click(perform_search, [search_query, search_type], [search_results])
    
    def _create_expert_tools_tab(self):
        """Create expert tools tab"""
        with gr.TabItem("🛠️ Expert Tools"):
            with gr.Row():
                with gr.Column():
                    gr.Markdown("### Upload New Content")
                    content_text = gr.Textbox(
                        label="Content",
                        placeholder="Paste offering description, case study, or solution details...",
                        lines=6
                    )
                    content_type = gr.Radio(
                        choices=["Offering/Solution", "Success Story"],
                        value="Offering/Solution",
                        label="Content Type"
                    )
                    add_btn = gr.Button("📥 Add to Knowledge Base", variant="primary")
                    add_status = gr.Textbox(label="Status", interactive=False)
                    
                    def add_content_wrapper(text, content_type):
                        collection_map = {
                            "Offering/Solution": "offerings",
                            "Success Story": "success_stories"
                        }
                        doc_type_map = {
                            "Offering/Solution": "offering",
                            "Success Story": "success_story"
                        }
                        return self.rag_engine.add_to_knowledge(
                            text, 
                            doc_type_map[content_type], 
                            collection_map[content_type]
                        )
                    
                    add_btn.click(add_content_wrapper, [content_text, content_type], [add_status])
                
                with gr.Column():
                    gr.Markdown("### Knowledge Base Stats")
                    stats_display = gr.Markdown(self._get_knowledge_stats())
    
    def _create_dashboard_tab(self):
        """Create dashboard metrics tab"""
        with gr.TabItem("📈 Dashboard"):
            gr.Markdown("### Performance Metrics")
            
            with gr.Row():
                with gr.Column():
                    stats = self._get_knowledge_stats()
                    gr.Markdown(f"**Knowledge Base Stats:**\n{stats}")
                
                with gr.Column():
                    gr.Markdown("**System Performance:**")
                    gr.Markdown("- **Search Speed**: < 100ms")
                    gr.Markdown("- **Model**: TF-IDF + Ollama")
                    gr.Markdown("- **Security**: PII Masking Active")
            
            gr.Markdown("---")
            gr.Markdown("### Recent Activity")
            activity_df = gr.Dataframe(
                value=pd.DataFrame([
                    ["Now", "System started", "TF-IDF Loaded", self.username],
                    ["Ready", self.sample_result, "Sample Data", "System"],
                    ["Active", "Chat available", "Sales Assistant", self.username],
                    ["Ready", "GAP Analysis", "Feature Available", "System"]
                ], columns=["Time", "Action", "Topic", "User"])
            )
    
    def _get_knowledge_stats(self):
        """Get knowledge base statistics"""
        stats = []
        for key, name in settings.COLLECTIONS.items():
            try:
                collection = self.rag_engine.vector_store.get_collection(key)
                count = collection.count()
                stats.append(f"- **{key.replace('_', ' ').title()}**: {count} documents")
            except:
                stats.append(f"- **{key}**: Collection not found")
        
        return "\n".join(stats)