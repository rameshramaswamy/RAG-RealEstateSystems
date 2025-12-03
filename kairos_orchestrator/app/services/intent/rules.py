import re
from app.services.intent.schema import UserIntent

class RuleBasedIntent:
    # Compile regex once at startup for speed
    PATTERNS = {
        "workspace": re.compile(r"\b(desk|office|meeting|work|conference|boardroom)\b", re.IGNORECASE),
        "gym": re.compile(r"\b(gym|fitness|workout|weights|treadmill)\b", re.IGNORECASE),
        "hotel": re.compile(r"\b(hotel|room|stay|sleep|bed)\b", re.IGNORECASE),
        "wellness": re.compile(r"\b(yoga|spa|massage|meditation)\b", re.IGNORECASE),
    }

    URGENCY_PATTERNS = re.compile(r"\b(now|asap|tonight|immediately)\b", re.IGNORECASE)

    @staticmethod
    def extract(query: str) -> UserIntent | None:
        """
        Returns UserIntent if confidence is high, else None (fall back to LLM).
        """
        # 1. Detect Category
        detected_category = "general"
        for category, pattern in RuleBasedIntent.PATTERNS.items():
            if pattern.search(query):
                detected_category = category
                break
        
        # If query is complex (long), trusting regex might be risky. 
        # But if it's short (< 5 words) and matched a keyword, we trust it.
        word_count = len(query.split())
        
        if detected_category != "general" and word_count < 6:
            # 2. Detect Urgency
            urgency = "low"
            if RuleBasedIntent.URGENCY_PATTERNS.search(query):
                urgency = "high"
                
            return UserIntent(
                category=detected_category,
                search_query_optimized=query, # Simple queries don't need rewriting
                urgency=urgency,
                amenities=[], # Rules for amenities are complex, leave empty
                min_capacity=None
            )
            
        return None