# services/gap_analysis_service.py
import re
import json
from typing import List, Dict, Any
from datetime import datetime
from core.rag_engine import RAGEngine
from config.settings import settings

class GapAnalysisService:
    def __init__(self, rag_engine: RAGEngine):
        self.rag_engine = rag_engine
        
    def analyze_gaps(self, opportunity_description: str) -> Dict[str, Any]:
        """
        Analyze gaps between opportunity requirements and existing offerings
        
        Args:
            opportunity_description: The opportunity or customer requirements
            
        Returns:
            Dictionary with gap analysis results
        """
        # Extract requirements from opportunity
        requirements = self._extract_requirements(opportunity_description)
        
        # Search for matching offerings for each requirement
        matched_offerings = []
        missing_requirements = []
        
        for requirement in requirements:
            # Search for this requirement in offerings
            results = self.rag_engine.search_knowledge(
                requirement["text"], 
                "offerings", 
                n_results=3
            )
            
            if results and results[0]['score'] > 0.3:  # Threshold for match
                best_match = results[0]
                matched_offerings.append({
                    "requirement": requirement["text"],
                    "matched_offering": best_match["content"],
                    "match_score": best_match["score"],
                    "category": requirement.get("category", "unspecified"),
                    "offering_id": best_match.get("id", "")
                })
            else:
                # No matches found - this is a gap
                missing_requirements.append({
                    "requirement": requirement["text"],
                    "category": requirement.get("category", "unspecified"),
                    "priority": requirement.get("priority", "medium")
                })
        
        # Calculate coverage metrics
        total_requirements = len(requirements)
        matched_count = len(matched_offerings)
        gap_count = len(missing_requirements)
        
        coverage_percentage = (matched_count / total_requirements * 100) if total_requirements > 0 else 0
        
        # Generate recommendations
        recommendations = self._generate_recommendations(matched_offerings, missing_requirements, coverage_percentage)
        
        return {
            "requirements_identified": requirements[:10],  # Limit to 10
            "matched_offerings": matched_offerings[:10],   # Limit to 10
            "missing_requirements": missing_requirements[:10],  # Limit to 10
            "metrics": {
                "total_requirements": total_requirements,
                "matched_count": matched_count,
                "gap_count": gap_count,
                "coverage_percentage": round(coverage_percentage, 2)
            },
            "recommendations": recommendations,
            "summary": self._generate_summary(coverage_percentage, gap_count),
            "opportunity_summary": opportunity_description[:500] + ("..." if len(opportunity_description) > 500 else "")
        }
    
    def _extract_requirements(self, text: str) -> List[Dict[str, Any]]:
        """
        Extract requirements from opportunity description
        """
        requirements = []
        text_lower = text.lower()
        
        # Common requirement patterns
        requirement_patterns = [
            # Technology requirements
            ("cloud", "Cloud & Infrastructure"),
            ("ai", "Artificial Intelligence"),
            ("ml", "Machine Learning"),
            ("analytics", "Data & Analytics"),
            ("data", "Data & Analytics"),
            ("security", "Security & Compliance"),
            ("cyber", "Security & Compliance"),
            ("mobile", "Mobile Solutions"),
            ("iot", "IoT"),
            ("blockchain", "Blockchain"),
            ("automation", "Automation"),
            ("rpa", "Automation"),
            ("integration", "Integration"),
            ("api", "Integration"),
            ("digital", "Digital Transformation"),
            ("transformation", "Digital Transformation"),
            
            # Business requirements
            ("cost", "Cost Optimization"),
            ("efficiency", "Operational Efficiency"),
            ("scalability", "Scalability"),
            ("compliance", "Compliance"),
            ("customer", "Customer Experience"),
            ("cx", "Customer Experience"),
            ("erp", "Enterprise Systems"),
            ("crm", "Enterprise Systems")
        ]
        
        # Split into sentences
        sentences = [s.strip() for s in re.split(r'[.!?]+', text) if s.strip()]
        
        for sentence in sentences[:20]:  # Limit to 20 sentences
            if len(sentence.split()) >= 3:  # Meaningful sentences only
                # Check for patterns
                category = "General"
                for keyword, cat in requirement_patterns:
                    if keyword in sentence.lower():
                        category = cat
                        break
                
                requirements.append({
                    "text": sentence,
                    "category": category,
                    "priority": self._determine_priority(sentence),
                    "length": len(sentence.split())
                })
        
        # Sort by priority and length
        requirements.sort(key=lambda x: (x['priority'] == 'high', x['priority'] == 'medium', -x['length']))
        
        return requirements[:15]  # Return top 15 requirements
    
    def _determine_priority(self, text: str) -> str:
        """Determine priority based on keywords in text"""
        text_lower = text.lower()
        
        high_priority_words = ["must", "essential", "critical", "required", "mandatory", 
                              "urgent", "immediate", "key", "vital", "necessary"]
        low_priority_words = ["nice to have", "optional", "future", "could", "might", 
                             "potential", "consider", "explore", "if possible"]
        
        if any(word in text_lower for word in high_priority_words):
            return "high"
        elif any(word in text_lower for word in low_priority_words):
            return "low"
        else:
            return "medium"
    
    def _generate_recommendations(self, matched: List[Dict], gaps: List[Dict], coverage: float) -> List[str]:
        """Generate actionable recommendations based on gap analysis"""
        recommendations = []
        
        if gaps:
            recommendations.append(f"🚨 **Critical Gaps Identified ({len(gaps)})**")
            high_gaps = [g for g in gaps if g['priority'] == 'high']
            if high_gaps:
                recommendations.append(f"- {len(high_gaps)} high-priority gaps need immediate attention")
            recommendations.append("")
        
        if matched:
            recommendations.append(f"✅ **Strong Matches Found ({len(matched)})**")
            high_matches = [m for m in matched if m.get("match_score", 0) > 0.6]
            if high_matches:
                recommendations.append(f"- {len(high_matches)} offerings with strong match (>60% score)")
            recommendations.append("")
        
        # Coverage-based recommendations
        if coverage >= 80:
            recommendations.append("🎯 **Overall Assessment: Excellent Fit**")
            recommendations.append("- High coverage indicates strong alignment")
            recommendations.append("- Focus on customization and pricing strategy")
        elif coverage >= 60:
            recommendations.append("🎯 **Overall Assessment: Good Fit**")
            recommendations.append("- Moderate coverage, some gaps need addressing")
            recommendations.append("- Consider partnerships or custom development for gaps")
        elif coverage >= 40:
            recommendations.append("🎯 **Overall Assessment: Partial Fit**")
            recommendations.append("- Significant gaps require attention")
            recommendations.append("- Consider building new offerings or extensive customization")
        else:
            recommendations.append("🎯 **Overall Assessment: Poor Fit**")
            recommendations.append("- Low coverage indicates major gaps")
            recommendations.append("- Consider declining or major solution development")
        
        # Specific action items
        recommendations.append("")
        recommendations.append("📋 **Action Items:**")
        recommendations.append("1. Review matched offerings for customization")
        recommendations.append("2. Address high-priority gaps first")
        recommendations.append("3. Engage solution architects for complex requirements")
        recommendations.append("4. Schedule follow-up with CoE team")
        
        return recommendations
    
    def _generate_summary(self, coverage: float, gap_count: int) -> str:
        """Generate a summary of the gap analysis"""
        if coverage >= 80:
            return f"✅ Excellent Fit ({coverage:.1f}% coverage) - Only {gap_count} minor gaps"
        elif coverage >= 60:
            return f"⚠ Good Fit ({coverage:.1f}% coverage) - {gap_count} gaps need attention"
        elif coverage >= 40:
            return f"⚠ Partial Fit ({coverage:.1f}% coverage) - {gap_count} significant gaps"
        else:
            return f"❌ Poor Fit ({coverage:.1f}% coverage) - {gap_count} critical gaps"
    
    def generate_detailed_report(self, opportunity_description: str) -> Dict[str, Any]:
        """Generate a comprehensive gap report"""
        analysis = self.analyze_gaps(opportunity_description)
        
        # Format for report
        report = {
            "report_metadata": {
                "title": "GAP Analysis Report",
                "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "generated_by": "Sales EVA GAP Analyzer",
                "version": "1.0"
            },
            "opportunity_overview": {
                "summary": analysis["opportunity_summary"],
                "total_requirements": analysis["metrics"]["total_requirements"]
            },
            "analysis_results": {
                "coverage_percentage": analysis["metrics"]["coverage_percentage"],
                "matched_count": analysis["metrics"]["matched_count"],
                "gap_count": analysis["metrics"]["gap_count"],
                "summary": analysis["summary"]
            },
            "detailed_findings": {
                "requirements_identified": analysis["requirements_identified"],
                "matched_offerings": analysis["matched_offerings"],
                "missing_requirements": analysis["missing_requirements"]
            },
            "recommendations": analysis["recommendations"],
            "next_steps": [
                "Review matched offerings for relevance",
                "Prioritize gap closure based on business impact",
                "Engage solution architects for complex requirements",
                "Update opportunity pipeline with findings"
            ]
        }
        
        return report