from app.core.config import settings
from typing import Dict, Any

class PricingEngine:
    @staticmethod
    def calculate_dynamic_price(
        base_price: float, 
        view_count: int, 
        intent_urgency: str = "low"
    ) -> Dict[str, Any]:
        """
        Calculates price with strictly enforced floor/ceiling limits.
        """
        multipliers = []
        explanation = []
        
        # 1. Demand Logic
        demand_factor = 1.0
        if view_count > settings.DEMAND_THRESHOLD:
            # Logarithmic scaling: heavily viewed items get pricier, but diminishing returns
            surge = min(1.0 + (view_count / 500.0), settings.MAX_PRICE_MULTIPLIER)
            demand_factor = surge
            multipliers.append(demand_factor)
            explanation.append("High Demand")

        # 2. Urgency Logic
        urgency_factor = 1.0
        if intent_urgency == "high":
            urgency_factor = 1.05
            multipliers.append(urgency_factor)
            explanation.append("Urgency Premium")
            
        # 3. Calculate Raw Price
        total_multiplier = demand_factor * urgency_factor
        
        # 4. SAFETY: Apply Guardrails
        # Clamp multiplier between 0.8 and 2.0
        safe_multiplier = max(
            settings.MIN_PRICE_MULTIPLIER, 
            min(total_multiplier, settings.MAX_PRICE_MULTIPLIER)
        )
        
        final_price = round(base_price * safe_multiplier, 2)
        
        return {
            "final_price": final_price,
            "original_price": base_price,
            "multiplier_applied": round(safe_multiplier, 2),
            "is_dynamic": safe_multiplier != 1.0,
            "reasons": explanation
        }

pricing_engine = PricingEngine()