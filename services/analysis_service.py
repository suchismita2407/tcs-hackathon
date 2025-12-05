# services/analysis_service.py
from core.rag_engine import RAGEngine
from services.gap_analysis_service import GapAnalysisService

class AnalysisService:
    def __init__(self, rag_engine):
        self.rag_engine = rag_engine
        self.gap_analyzer = GapAnalysisService(rag_engine)
    
    def analyze_opportunity(self, opportunity_desc):
        """Analyze opportunity against offerings"""
        if not opportunity_desc.strip():
            return "## Please enter opportunity description", []
        
        # Search for relevant offerings
        offerings = self.rag_engine.search_knowledge(opportunity_desc, "offerings", n_results=5)
        
        # Search for relevant success stories
        stories = self.rag_engine.search_knowledge(opportunity_desc, "success_stories", n_results=2)
        
        # Perform GAP analysis
        gap_analysis = self.gap_analyzer.analyze_gaps(opportunity_desc)
        
        # Generate analysis
        analysis = self._generate_analysis(opportunity_desc, offerings, stories, gap_analysis)
        
        return analysis, offerings
    
    def _generate_analysis(self, opportunity_desc, offerings, stories, gap_analysis):
        """Generate analysis report"""
        analysis = f"## 📊 Opportunity Analysis\n\n"
        analysis += f"**Opportunity:** {opportunity_desc[:300]}...\n\n"
        
        # GAP Analysis Summary
        analysis += "### 🔍 GAP Analysis Summary\n"
        analysis += f"**{gap_analysis['summary']}**\n\n"
        analysis += f"- **Requirements Identified:** {gap_analysis['metrics']['total_requirements']}\n"
        analysis += f"- **Matched Offerings:** {gap_analysis['metrics']['matched_count']}\n"
        analysis += f"- **Gaps Found:** {gap_analysis['metrics']['gap_count']}\n"
        analysis += f"- **Coverage:** {gap_analysis['metrics']['coverage_percentage']}%\n\n"
        
        # Top offerings
        if offerings:
            analysis += "### 🎯 Top Matching Offerings\n"
            for i, item in enumerate(offerings[:3], 1):
                analysis += f"**{i}. Score: {item['score']:.2f}**\n"
                analysis += f"{item['content'][:200]}...\n\n"
        else:
            analysis += "### ⚠ No direct offering matches found\n\n"
        
        # Success stories
        if stories:
            analysis += "### 📚 Relevant Success Stories\n"
            for i, item in enumerate(stories[:2], 1):
                analysis += f"{i}. {item['content'][:150]}...\n"
            analysis += "\n"
        
        # Key recommendations
        if gap_analysis['recommendations']:
            analysis += "### 🎯 Key Recommendations\n"
            for rec in gap_analysis['recommendations'][:5]:  # Top 5 recommendations
                analysis += f"- {rec}\n"
        
        return analysis
    
    def generate_gap_report(self, opportunity_desc):
        """Generate detailed gap analysis report"""
        if not opportunity_desc.strip():
            return {"error": "Please enter opportunity description first"}
        
        return self.gap_analyzer.generate_detailed_report(opportunity_desc)
    
    def get_gap_analysis(self, opportunity_desc):
        """Get gap analysis results"""
        if not opportunity_desc.strip():
            return {"error": "Please enter opportunity description"}
        
        return self.gap_analyzer.analyze_gaps(opportunity_desc)
    
    def _identify_technologies(self, text):
        """Identify technologies mentioned in text"""
        tech_keywords = {
            "AI": ["ai", "artificial intelligence", "machine learning", "deep learning"],
            "Cloud": ["cloud", "aws", "azure", "gcp", "cloud migration"],
            "Security": ["security", "cybersecurity", "encryption"],
            "Data": ["data", "analytics", "big data", "database"],
            "Mobile": ["mobile", "app", "android", "ios"],
            "IoT": ["iot", "internet of things", "sensor"],
            "Blockchain": ["blockchain", "crypto"],
            "Automation": ["automation", "rpa"],
            "Integration": ["integration", "api", "microservices"]
        }
        
        identified_tech = []
        for tech, keywords in tech_keywords.items():
            if any(keyword in text.lower() for keyword in keywords):
                identified_tech.append(tech)
        
        return identified_tech if identified_tech else ["General Technology"]