import asyncio
from typing import List, Dict, Any
from models.trip_models import BudgetBreakdown, BudgetSummary, BudgetItem, AccommodationType, ActivityType

class BudgetService:
    def __init__(self):
        # Budget templates for different destinations and travel styles
        self.budget_templates = {
            "japan": {
                "accommodation": {"budget": 8000, "mid": 15000, "luxury": 30000},
                "food": {"budget": 2000, "mid": 4000, "luxury": 8000},
                "transportation": {"budget": 1500, "mid": 3000, "luxury": 5000},
                "activities": {"budget": 2000, "mid": 4000, "luxury": 8000},
                "shopping": {"budget": 1000, "mid": 3000, "luxury": 6000}
            },
            "thailand": {
                "accommodation": {"budget": 3000, "mid": 6000, "luxury": 15000},
                "food": {"budget": 1000, "mid": 2000, "luxury": 4000},
                "transportation": {"budget": 800, "mid": 1500, "luxury": 3000},
                "activities": {"budget": 1500, "mid": 3000, "luxury": 6000},
                "shopping": {"budget": 800, "mid": 2000, "luxury": 4000}
            },
            "singapore": {
                "accommodation": {"budget": 6000, "mid": 12000, "luxury": 25000},
                "food": {"budget": 1500, "mid": 3000, "luxury": 6000},
                "transportation": {"budget": 1000, "mid": 2000, "luxury": 4000},
                "activities": {"budget": 2500, "mid": 5000, "luxury": 10000},
                "shopping": {"budget": 1200, "mid": 3000, "luxury": 6000}
            }
        }
        
    async def calculate_budget(
        self,
        destination: str,
        duration: int,
        travelers: int,
        accommodation_type: AccommodationType,
        activities: List[ActivityType]
    ) -> BudgetSummary:
        """
        Calculate detailed budget breakdown based on destination and preferences
        """
        try:
            # Get budget template for destination
            destination_lower = destination.lower()
            template = self.budget_templates.get(destination_lower, self.budget_templates["japan"])
            
            # Determine budget level based on accommodation type
            budget_level = "mid"
            if accommodation_type == AccommodationType.HOSTEL:
                budget_level = "budget"
            elif accommodation_type == AccommodationType.RESORT:
                budget_level = "luxury"
            
            breakdown = []
            
            # Accommodation
            accommodation_cost = template["accommodation"][budget_level] * duration * travelers
            breakdown.append(BudgetItem(
                category="Accommodation",
                amount=accommodation_cost,
                description=f"{accommodation_type.value.title()} for {duration} nights"
            ))
            
            # Food
            food_cost = template["food"][budget_level] * duration * travelers
            breakdown.append(BudgetItem(
                category="Food & Dining",
                amount=food_cost,
                description=f"Daily meals for {duration} days"
            ))
            
            # Transportation
            transport_cost = template["transportation"][budget_level] * duration * travelers
            breakdown.append(BudgetItem(
                category="Transportation",
                amount=transport_cost,
                description="Local transport, metro, taxis"
            ))
            
            # Activities
            activity_cost = template["activities"][budget_level] * duration * travelers
            breakdown.append(BudgetItem(
                category="Activities & Sightseeing",
                amount=activity_cost,
                description=f"Tours, attractions, {', '.join([a.value for a in activities])}"
            ))
            
            # Shopping
            shopping_cost = template["shopping"][budget_level] * travelers
            breakdown.append(BudgetItem(
                category="Shopping & Souvenirs",
                amount=shopping_cost,
                description="Local shopping and souvenirs"
            ))
            
            # Flights (estimated)
            flight_cost = self._estimate_flight_cost(destination) * travelers
            breakdown.append(BudgetItem(
                category="Flights",
                amount=flight_cost,
                description=f"Round trip to {destination}"
            ))
            
            # Miscellaneous
            misc_cost = 2000 * travelers
            breakdown.append(BudgetItem(
                category="Miscellaneous",
                amount=misc_cost,
                description="Insurance, tips, unexpected expenses"
            ))
            
            total_budget = sum(item.amount for item in breakdown)
            
            # Generate recommendations
            recommendations = self._generate_budget_recommendations(
                destination, budget_level, total_budget, duration
            )
            
            return BudgetSummary(
                total_budget=total_budget,
                breakdown=breakdown,
                recommendations=recommendations
            )
            
        except Exception as e:
            print(f"Budget calculation error: {e}")
            # Return fallback budget
            return self._create_fallback_budget(destination, duration, travelers)
    
    def _estimate_flight_cost(self, destination: str) -> float:
        """
        Estimate flight cost based on destination
        """
        flight_costs = {
            "japan": 25000,
            "thailand": 18000,
            "singapore": 22000,
            "malaysia": 20000,
            "vietnam": 16000,
            "indonesia": 17000,
            "philippines": 19000,
            "south korea": 23000,
            "china": 20000,
            "taiwan": 21000
        }
        
        destination_lower = destination.lower()
        return flight_costs.get(destination_lower, 20000)
    
    def _generate_budget_recommendations(
        self,
        destination: str,
        budget_level: str,
        total_budget: float,
        duration: int
    ) -> List[str]:
        """
        Generate personalized budget recommendations
        """
        recommendations = []
        
        if budget_level == "budget":
            recommendations.extend([
                "Consider staying in hostels or budget hotels",
                "Use public transportation instead of taxis",
                "Try local street food for authentic and cheap meals",
                "Book activities in advance for better prices",
                "Travel during off-peak season for lower costs"
            ])
        elif budget_level == "mid":
            recommendations.extend([
                "Mix luxury and budget experiences for best value",
                "Book hotels with breakfast included",
                "Use combination of public transport and occasional taxis",
                "Try both local restaurants and fine dining",
                "Book popular attractions online to avoid queues"
            ])
        else:  # luxury
            recommendations.extend([
                "Consider luxury hotels with all-inclusive packages",
                "Book private tours for personalized experiences",
                "Reserve tables at high-end restaurants in advance",
                "Use premium transportation services",
                "Consider travel insurance for peace of mind"
            ])
        
        # Destination-specific recommendations
        if destination.lower() == "japan":
            recommendations.extend([
                "Get a Japan Rail Pass if traveling between cities",
                "Try convenience store food for budget meals",
                "Visit temples and shrines (many are free)",
                "Use IC cards for easy transportation"
            ])
        elif destination.lower() == "thailand":
            recommendations.extend([
                "Bargain at markets for better prices",
                "Use Grab app for reliable taxi service",
                "Try street food for authentic Thai cuisine",
                "Book island tours in advance during peak season"
            ])
        
        return recommendations[:8]  # Limit to 8 recommendations
    
    def _create_fallback_budget(
        self,
        destination: str,
        duration: int,
        travelers: int
    ) -> BudgetSummary:
        """
        Create a basic fallback budget if calculation fails
        """
        breakdown = [
            BudgetItem(category="Accommodation", amount=5000 * duration * travelers, description="Hotel costs"),
            BudgetItem(category="Food", amount=2000 * duration * travelers, description="Daily meals"),
            BudgetItem(category="Transportation", amount=1000 * duration * travelers, description="Local transport"),
            BudgetItem(category="Activities", amount=3000 * duration * travelers, description="Sightseeing"),
            BudgetItem(category="Flights", amount=20000 * travelers, description="Round trip flights"),
            BudgetItem(category="Miscellaneous", amount=2000 * travelers, description="Other expenses")
        ]
        
        total = sum(item.amount for item in breakdown)
        
        return BudgetSummary(
            total_budget=total,
            breakdown=breakdown,
            recommendations=[
                "Book flights in advance for better prices",
                "Use public transportation to save money",
                "Try local cuisine for authentic experience"
            ]
        ) 