"""
CARES-Transit - Route Preference Service
Implements Bayesian route preference learning (Eq.8).
"""
from typing import Optional, Dict, List
from datetime import datetime
import math
import logging

from .firebase_service import get_firebase_service

logger = logging.getLogger(__name__)


class RoutePreferenceService:
    """
    Service for Bayesian route preference learning.
    
    Implements Eq.8: P(route_i|D) = P(D|route_i) * P(route_i)
    
    Uses travel history to learn user preferences and predict likely routes.
    """
    
    def __init__(self):
        self.firebase = get_firebase_service()
        
        # Prior probabilities (can be set based on population data)
        self.default_prior = 0.1
    
    async def record_travel(self, user_id: str, route_id: str) -> bool:
        """
        Record a completed travel on a route.
        Updates the travel count for Bayesian learning.
        
        Args:
            user_id: User identifier
            route_id: Route taken
        
        Returns:
            True if recorded successfully
        """
        routes = await self.firebase.get_user_routes(user_id)
        
        current_count = 0
        if route_id in routes:
            current_count = routes[route_id].get("travel_count", 0)
        
        success = await self.firebase.update_route_preference(
            user_id=user_id,
            route_id=route_id,
            travel_count=current_count + 1
        )
        
        if success:
            logger.info(f"Recorded travel for user {user_id} on route {route_id}")
        
        return success
    
    async def get_route_probability(
        self,
        user_id: str,
        route_id: str,
        context: Optional[Dict] = None
    ) -> float:
        """
        Calculate posterior probability for a route given user history.
        
        P(route_i|D) ∝ P(D|route_i) * P(route_i)
        
        Args:
            user_id: User identifier
            route_id: Route to calculate probability for
            context: Optional context (time of day, location, etc.)
        
        Returns:
            Probability [0, 1]
        """
        routes = await self.firebase.get_user_routes(user_id)
        
        if not routes:
            return self.default_prior
        
        # Calculate total travels
        total_travels = sum(r.get("travel_count", 0) for r in routes.values())
        
        if total_travels == 0:
            return self.default_prior
        
        # Get travel count for this route
        route_data = routes.get(route_id, {})
        route_count = route_data.get("travel_count", 0)
        
        # Simple MLE estimate (can be enhanced with Dirichlet prior)
        # P(route_i) = (count + α) / (total + α * K)
        alpha = 1.0  # Laplace smoothing
        num_routes = len(routes)
        
        probability = (route_count + alpha) / (total_travels + alpha * num_routes)
        
        # Apply context-based adjustments if provided
        if context:
            probability = self._apply_context(probability, context)
        
        return probability
    
    def _apply_context(self, base_prob: float, context: Dict) -> float:
        """
        Apply contextual adjustments to route probability.
        
        Args:
            base_prob: Base probability from history
            context: Contextual factors
        
        Returns:
            Adjusted probability
        """
        adjusted = base_prob
        
        # Time-of-day adjustment
        if "hour" in context:
            hour = context["hour"]
            # Peak hours (7-9 AM, 5-7 PM) might have different patterns
            if 7 <= hour <= 9 or 17 <= hour <= 19:
                adjusted *= 1.1  # Slightly boost during commute hours
        
        # Day of week adjustment
        if "day_of_week" in context:
            day = context["day_of_week"]
            if day >= 5:  # Weekend
                adjusted *= 0.9  # Slightly reduce for weekend patterns
        
        # Normalize to [0, 1]
        return min(max(adjusted, 0.0), 1.0)
    
    async def get_all_route_probabilities(
        self,
        user_id: str,
        candidate_routes: List[str],
        context: Optional[Dict] = None
    ) -> Dict[str, float]:
        """
        Get probabilities for all candidate routes.
        
        Args:
            user_id: User identifier
            candidate_routes: List of route IDs to evaluate
            context: Optional context
        
        Returns:
            Dict mapping route_id to probability
        """
        probabilities = {}
        
        for route_id in candidate_routes:
            prob = await self.get_route_probability(user_id, route_id, context)
            probabilities[route_id] = prob
        
        # Normalize to sum to 1
        total = sum(probabilities.values())
        if total > 0:
            probabilities = {k: v / total for k, v in probabilities.items()}
        
        return probabilities
    
    async def get_most_likely_route(
        self,
        user_id: str,
        candidate_routes: List[str],
        context: Optional[Dict] = None
    ) -> Optional[str]:
        """
        Get the most likely route from candidates.
        
        Args:
            user_id: User identifier
            candidate_routes: List of route IDs
            context: Optional context
        
        Returns:
            Most likely route_id or None
        """
        if not candidate_routes:
            return None
        
        probabilities = await self.get_all_route_probabilities(
            user_id, candidate_routes, context
        )
        
        if not probabilities:
            return candidate_routes[0]
        
        return max(probabilities, key=probabilities.get)
    
    async def get_user_route_stats(self, user_id: str) -> Dict[str, Any]:
        """
        Get route usage statistics for a user.
        
        Returns:
            Dict with route stats including counts and probabilities
        """
        routes = await self.firebase.get_user_routes(user_id)
        
        if not routes:
            return {"total_routes": 0, "total_travels": 0, "routes": []}
        
        total_travels = sum(r.get("travel_count", 0) for r in routes.values())
        
        route_stats = []
        for route_id, data in routes.items():
            count = data.get("travel_count", 0)
            prob = count / total_travels if total_travels > 0 else 0
            route_stats.append({
                "route_id": route_id,
                "travel_count": count,
                "probability": prob,
                "last_updated": data.get("updated_at")
            })
        
        # Sort by count descending
        route_stats.sort(key=lambda x: x["travel_count"], reverse=True)
        
        return {
            "total_routes": len(routes),
            "total_travels": total_travels,
            "routes": route_stats
        }


# Type hint
from typing import Any


# Singleton instance
_route_service: Optional[RoutePreferenceService] = None


def get_route_service() -> RoutePreferenceService:
    """Get or create the route preference service singleton."""
    global _route_service
    if _route_service is None:
        _route_service = RoutePreferenceService()
    return _route_service
