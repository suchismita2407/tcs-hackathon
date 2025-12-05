# core/security.py
import re
from config.settings import settings

class SecurityGuard:
    def __init__(self):
        self.pii_patterns = settings.PII_PATTERNS
        self.profanity_list = settings.PROFANITY_LIST
        self.sales_keywords = settings.SALES_CONTEXT_KEYWORDS
    
    def sanitize_text(self, text):
        """Check for profanity and sales relevance"""
        if not isinstance(text, str):
            return False, "Invalid text type"
        
        for word in self.profanity_list:
            if word.lower() in text.lower():
                return False, "Contains inappropriate content"
        
        return True, "ok"
    
    def mask_pii(self, text):
        """Replace PII patterns"""
        masked = text
        for pattern, replacement in self.pii_patterns.items():
            masked = re.sub(pattern, replacement, masked)
        return masked
    
    def validate_input(self, text, min_length=1, max_length=10000):
        """Validate input text"""
        if not isinstance(text, str):
            return False, "Input must be text"
        
        if len(text) < min_length:
            return False, f"Input too short (minimum {min_length} characters)"
        
        if len(text) > max_length:
            return False, f"Input too long (maximum {max_length} characters)"
        
        # Check for SQL injection patterns
        sql_patterns = [
            r"(?i)(\b(SELECT|INSERT|UPDATE|DELETE|DROP|UNION|EXEC|ALTER|CREATE|TRUNCATE)\b)",
            r"(\b(OR|AND)\s+['\"]?\d+['\"]?\s*[=<>])",
            r"(--|\#|/\*|\*/)",
        ]
        
        for pattern in sql_patterns:
            if re.search(pattern, text.lower()):
                return False, "Potential security issue detected"
        
        return True, "Valid input"