import os
import uuid
import asyncio
from datetime import datetime, date, timedelta
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv
from pydantic import SecretStr
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain.chains import LLMChain
import json

from models.trip_models import (
    TripRequest, TripResponse, DayPlan, Activity, Location, 
    Flight, Hotel, BudgetSummary, BudgetItem, WeatherInfo,
    ActivityType, TravelStyle, AccommodationType, DataSourceSummary, DataSource
)
from services.flight_service import FlightService
from services.hotel_service import HotelService
from services.budget_service import BudgetService
from services.map_service import MapService

load_dotenv()

class TripPlanner:
    def __init__(self):
        api_key_str = os.getenv("OPENAI_API_KEY")
        if not api_key_str:
            raise ValueError("OPENAI_API_KEY environment variable is required")
        
        api_key = SecretStr(api_key_str)
        self.llm = ChatOpenAI(
            api_key=api_key,
            model="gpt-4o-mini",  # Switched to GPT-4o-mini for cost optimization
            temperature=0.7
        )
        self.flight_service = FlightService()
        self.hotel_service = HotelService()
        self.budget_service = BudgetService()
        self.map_service = MapService()
        self.trips_db = {}  # In-memory storage (replace with proper DB)

    async def create_trip_plan(
        self,
        destination: str,
        duration: int,
        budget: float,
        preferences: List[TravelStyle],
        travelers: int,
        origin: Optional[str] = None,
        start_date: Optional[date] = None,
        accommodation_type: Optional[AccommodationType] = None,
        activities: Optional[List[ActivityType]] = None,
        special_requirements: Optional[str] = None
    ) -> TripResponse:
        """
        Create a comprehensive AI-powered trip plan using real API data for flights, hotels, and attractions
        """
        trip_id = str(uuid.uuid4())
        if not start_date:
            start_date = date.today() + timedelta(days=30)
        end_date = start_date + timedelta(days=duration - 1)

        # Fetch real data first
        flights = await self._get_flights(origin or "DEL", destination, start_date, travelers)
        hotels = await self._get_hotels(destination, start_date, end_date, travelers, accommodation_type)
        map_service = MapService()
        attractions = await map_service.get_attractions(destination)
        weather_forecast = await self._get_weather_forecast(destination, start_date, end_date)

        # Use real data in itinerary
        itinerary = await self._generate_itinerary_with_real_data(
            destination, duration, budget, preferences, activities, special_requirements,
            hotels, flights, attractions, weather_forecast
        )

        # Use real data in budget
        budget_breakdown = self._calculate_budget_with_real_data(
            hotels, flights, attractions, duration, travelers
        )

        # Create day plans (use real hotels and attractions)
        day_plans = await self._create_day_plans(
            itinerary, hotels, start_date, duration, activities
        )

        # Generate recommendations
        recommendations = await self._generate_recommendations(
            destination, preferences, budget, duration
        )

        # Create data source summary
        hotels_source = hotels[0].data_source if hotels else DataSource.DEMO_DATA
        weather_source = weather_forecast[0].data_source if weather_forecast else DataSource.DEMO_DATA
        
        data_sources = DataSourceSummary(
            hotels_source=hotels_source,
            weather_source=weather_source
        )

        trip_response = TripResponse(
            id=trip_id,
            destination=destination,
            duration=duration,
            total_budget=budget_breakdown.total_budget,
            user_budget=budget,  # Add this line
            travelers=travelers,
            start_date=start_date,
            end_date=end_date,
            day_plans=day_plans,
            flights=flights,
            hotels=hotels,
            budget_breakdown=budget_breakdown,
            weather_forecast=weather_forecast,
            recommendations=recommendations,
            data_sources=data_sources,
            created_at=datetime.now()
        )
        self.trips_db[trip_id] = trip_response
        return trip_response

    async def _generate_itinerary(
        self,
        destination: str,
        duration: int,
        budget: float,
        preferences: List[TravelStyle],
        activities: Optional[List[ActivityType]],
        special_requirements: Optional[str]
    ) -> Dict[str, Any]:
        """
        Generate AI-powered itinerary using LangChain
        """
        template = """
        You are an expert travel planner. Create a detailed {duration}-day itinerary for {destination} with a budget of ₹{budget}.
        
        Travel Style: {preferences}
        Preferred Activities: {activities}
        Special Requirements: {special_requirements}
        
        Create a JSON response with the following structure:
        {{
            "daily_activities": [
                {{
                    "day": 1,
                    "morning": ["activity1", "activity2"],
                    "afternoon": ["activity3", "activity4"],
                    "evening": ["activity5"],
                    "estimated_cost": 5000
                }}
            ],
            "must_visit_places": ["place1", "place2", "place3"],
            "local_cuisine": ["dish1", "dish2", "dish3"],
            "cultural_highlights": ["highlight1", "highlight2"],
            "budget_tips": ["tip1", "tip2", "tip3"]
        }}
        
        Focus on authentic experiences, local culture, and value for money.
        """
        
        prompt = PromptTemplate(
            template=template,
            input_variables=["destination", "duration", "budget", "preferences", "activities", "special_requirements"]
        )
        
        chain = LLMChain(llm=self.llm, prompt=prompt)
        
        response = await chain.arun(
            destination=destination,
            duration=duration,
            budget=budget,
            preferences=", ".join(preferences) if preferences else "general",
            activities=", ".join([a.value for a in activities]) if activities else "all",
            special_requirements=special_requirements or "none"
        )
        
        try:
            response_content = response.strip()
            print(f"[TripPlanner] Raw GPT itinerary response: {repr(response_content[:200])}")
            
            # Look for JSON object in the response
            start_idx = response_content.find('{')
            end_idx = response_content.rfind('}') + 1
            
            if start_idx != -1 and end_idx > start_idx:
                json_str = response_content[start_idx:end_idx]
                return json.loads(json_str)
            else:
                print(f"[TripPlanner] No JSON found in itinerary response")
                return self._create_fallback_itinerary(destination, duration)
        except Exception as e:
            print(f"[TripPlanner] Failed to parse itinerary JSON: {e}")
            # Fallback itinerary
            return self._create_fallback_itinerary(destination, duration)

    async def _generate_itinerary_with_real_data(
        self,
        destination: str,
        duration: int,
        budget: float,
        preferences: List[TravelStyle],
        activities: Optional[List[ActivityType]],
        special_requirements: Optional[str],
        hotels: List[Hotel],
        flights: List[Flight],
        attractions: List[Location],
        weather_forecast: List[WeatherInfo]
    ) -> Dict[str, Any]:
        """
        Generate itinerary using real hotels, flights, and attractions as context (no dummy variables)
        """
        from langchain_core.prompts import PromptTemplate
        from langchain_openai import ChatOpenAI
        from langchain_core.runnables import RunnableLambda
        import json
        hotel_names = ", ".join([h.name for h in hotels])
        flight_names = ", ".join([f"{f.airline} {f.flight_number}" for f in flights])
        attraction_names = ", ".join([a.name for a in attractions])
        weather_summary = ", ".join([f"{w.date}: {w.condition}" for w in weather_forecast])
        template = """
        You are an expert travel planner. Create a detailed {duration}-day itinerary for {destination} with a budget of ₹{budget}.
        Travel Style: {preferences}
        Preferred Activities: {activities}
        Special Requirements: {special_requirements}
        Available Hotels: {hotels}
        Available Flights: {flights}
        Must-Visit Attractions: {attractions}
        Weather Forecast: {weather}
        Create a JSON response with the following structure:
        {{
            "daily_activities": [
                {{
                    "day": 1,
                    "morning": ["activity1", "activity2"],
                    "afternoon": ["activity3", "activity4"],
                    "evening": ["activity5"],
                    "estimated_cost": 5000
                }}
            ],
            "must_visit_places": ["place1", "place2", "place3"],
            "local_cuisine": ["dish1", "dish2", "dish3"],
            "cultural_highlights": ["highlight1", "highlight2"],
            "budget_tips": ["tip1", "tip2", "tip3"]
        }}
        Focus on authentic experiences, local culture, and value for money. Use the real hotels, flights, and attractions provided above.
        """
        prompt = PromptTemplate(
            template=template,
            input_variables=[
                "destination", "duration", "budget", "preferences", "activities", "special_requirements",
                "hotels", "flights", "attractions", "weather"
            ]
        )
        chain = prompt | self.llm
        response = await chain.ainvoke({
            "destination": destination,
            "duration": duration,
            "budget": budget,
            "preferences": ", ".join([str(p) for p in preferences]) if preferences else "general",
            "activities": ", ".join([a.value for a in activities]) if activities else "all",
            "special_requirements": special_requirements or "none",
            "hotels": hotel_names,
            "flights": flight_names,
            "attractions": attraction_names,
            "weather": weather_summary
        })
        try:
            content = response.content
            if isinstance(content, str):
                print(f"[TripPlanner] Raw GPT real data response: {repr(content[:200])}")
                content = content.strip()
                
                # Look for JSON object in the response
                start_idx = content.find('{')
                end_idx = content.rfind('}') + 1
                
                if start_idx != -1 and end_idx > start_idx:
                    json_str = content[start_idx:end_idx]
                    return json.loads(json_str)
                else:
                    print(f"[TripPlanner] No JSON found in real data response")
                    return self._create_fallback_itinerary(destination, duration)
            else:
                import json as _json
                return _json.loads(_json.dumps(content))
        except Exception as e:
            print(f"[TripPlanner] Failed to parse real data JSON: {e}")
            return self._create_fallback_itinerary(destination, duration)

    async def _get_flights(self, origin: str, destination: str, start_date: date, travelers: int) -> List[Flight]:
        """
        Get flight options using real API
        """
        try:
            # Use the flight service to get real data
            flights = await self.flight_service.search_flights(
                origin=origin,
                destination=destination,
                date=start_date.strftime("%Y-%m-%d"),
                passengers=travelers
            )
            return flights
        except Exception as e:
            print(f"Error getting flights: {e}")
            return []

    async def _get_hotels(
        self,
        destination: str,
        check_in: date,
        check_out: date,
        travelers: int,
        accommodation_type: Optional[AccommodationType]
    ) -> List[Hotel]:
        """
        Get hotel options using real API
        """
        try:
            # Use the hotel service to get real data
            hotels = await self.hotel_service.search_hotels(
                city=destination,
                check_in=check_in,
                check_out=check_out,
                guests=travelers,
                budget_range=None  # Could be enhanced to use accommodation_type
            )
            return hotels
        except Exception as e:
            print(f"Error getting hotels: {e}")
            return []

    async def _calculate_budget(
        self,
        destination: str,
        duration: int,
        travelers: int,
        accommodation_type: Optional[AccommodationType],
        activities: Optional[List[ActivityType]]
    ) -> BudgetSummary:
        """
        Calculate detailed budget breakdown using budget service
        """
        try:
            # Use the budget service to calculate real budget estimates
            budget_summary = await self.budget_service.calculate_budget(
                destination=destination,
                duration=duration,
                travelers=travelers,
                accommodation_type=accommodation_type or AccommodationType.HOTEL,
                activities=activities or []
            )
            return budget_summary
        except Exception as e:
            print(f"Error calculating budget: {e}")
            # Fallback to basic estimates
            breakdown = [
                BudgetItem(category="Accommodation", amount=5000 * duration * travelers, description="Estimated hotel costs"),
                BudgetItem(category="Flights", amount=15000 * travelers, description="Estimated round trip flights"),
                BudgetItem(category="Food", amount=2000 * duration * travelers, description="Daily meals"),
                BudgetItem(category="Activities", amount=3000 * duration * travelers, description="Sightseeing and activities"),
                BudgetItem(category="Transportation", amount=1000 * duration * travelers, description="Local transport"),
                BudgetItem(category="Miscellaneous", amount=2000 * travelers, description="Shopping and extras")
            ]
            
            total = sum(item.amount for item in breakdown)
            
            return BudgetSummary(
                total_budget=total,
                breakdown=breakdown,
                recommendations=[
                    "Book flights 2-3 months in advance for better prices",
                    "Consider local transportation passes",
                    "Try local street food for authentic experience"
                ]
            )

    def _calculate_budget_with_real_data(
        self,
        hotels: List[Hotel],
        flights: List[Flight],
        attractions: List[Location],
        duration: int,
        travelers: int
    ) -> BudgetSummary:
        """
        Calculate budget using the lowest hotel and flight prices, and estimated activity costs
        """
        hotel_cost = 0
        if hotels:
            min_hotel = min(hotels, key=lambda h: h.price_per_night)
            hotel_cost = min_hotel.price_per_night * duration * travelers
        flight_cost = 0
        if flights:
            min_flight = min(flights, key=lambda f: f.price)
            flight_cost = min_flight.price * travelers
        activity_cost = 1000 * duration * travelers  # Estimate for activities
        total = hotel_cost + flight_cost + activity_cost
        from models.trip_models import BudgetItem, BudgetSummary
        breakdown = [
            BudgetItem(category="Hotel", amount=hotel_cost, description="Hotel cost for stay"),
            BudgetItem(category="Flight", amount=flight_cost, description="Flight cost for all travelers"),
            BudgetItem(category="Activities", amount=activity_cost, description="Estimated activities cost")
        ]
        return BudgetSummary(total_budget=total, breakdown=breakdown)

    async def _get_weather_forecast(self, destination: str, start_date: date, end_date: date) -> List[WeatherInfo]:
        """
        Get weather forecast for the trip duration using map service
        """
        try:
            # Use the map service to get real weather data
            weather_data = await self.map_service.get_weather_forecast(
                city=destination,
                start_date=start_date,
                end_date=end_date
            )
            return weather_data
        except Exception as e:
            print(f"Error getting weather forecast: {e}")
            # Return empty list if weather data is not available
            return []

    async def _get_city_cost_averages(self, city: str) -> dict:
        """
        Use GPT to get average costs for meals, activities, and transportation in the city.
        """
        from langchain_core.prompts import PromptTemplate
        prompt = PromptTemplate(
            template="""
            For the city of {city}, provide the following as a JSON object:
            {{
                "meal": average cost of a meal in INR,
                "activity": average cost of a sightseeing activity in INR,
                "transport": average cost of a local metro/bus ride in INR
            }}
            Only return the JSON object, no extra text.
            """,
            input_variables=["city"]
        )
        chain = prompt | self.llm
        try:
            response = await chain.ainvoke({"city": city})
            import json
            content = response.content if hasattr(response, 'content') else response
            if isinstance(content, str):
                # Debug: Print the raw response
                print(f"[TripPlanner] Raw GPT response for city costs: {repr(content[:200])}")
                # Try to extract JSON from the response
                content = content.strip()
                
                # Look for JSON object in the response
                start_idx = content.find('{')
                end_idx = content.rfind('}') + 1
                
                if start_idx != -1 and end_idx > start_idx:
                    json_str = content[start_idx:end_idx]
                    return json.loads(json_str)
                else:
                    print(f"[TripPlanner] No JSON found in response")
                    return {"meal": 800, "activity": 1000, "transport": 200}  # fallback values
            else:
                print(f"[TripPlanner] Unexpected GPT response type for city cost averages: {type(content)}")
                return {"meal": 800, "activity": 1000, "transport": 200}  # fallback values
        except Exception as e:
            print(f"[TripPlanner] Failed to get city cost averages from GPT: {e}")
            return {"meal": 800, "activity": 1000, "transport": 200}  # fallback values

    async def _get_gpt_day_plan(self, city: str, date: date, activities: Optional[list] = None) -> dict:
        """
        Use GPT to get a full day plan for the city and date, including at least 3 diverse activities, meal, and transport costs, tailored to user interests, with realistic varied costs.
        """
        from langchain_core.prompts import PromptTemplate
        prompt = PromptTemplate(
            template="""
            For {city} on {date}, provide a JSON object for a tourist day plan with at least 3 diverse activities (not just sightseeing), matching these interests: {activities}.
            Each activity should have a realistic, city-appropriate cost in INR (not all the same), a duration, and a short description. Activities should be varied (e.g., food, culture, adventure, shopping, etc. if relevant).
            Example:
            {{
                "activities": [
                    {{"name": "Central Park Walk", "cost": 0, "duration": "1h", "description": "Stroll through the park"}},
                    {{"name": "Museum of Modern Art", "cost": 1800, "duration": "2h", "description": "Explore modern art exhibits"}},
                    {{"name": "Broadway Show", "cost": 3500, "duration": "3h", "description": "See a famous musical"}}
                ],
                "meals": [
                    {{"type": 'breakfast', "location": "Hotel", "cost": 800}},
                    {{"type": 'lunch', "location": "Local Diner", "cost": 900}},
                    {{"type": 'dinner', "location": "Fine Dining", "cost": 2000}}
                ],
                "transportation": [
                    {{"type": "metro", "cost": 200, "description": "Unlimited metro pass"}}
                ]
            }}
            Only return the JSON object, no extra text.
            """,
            input_variables=["city", "date", "activities"]
        )
        chain = prompt | self.llm
        try:
            response = await chain.ainvoke({
                "city": city,
                "date": date.strftime('%A, %b %d'),
                "activities": ", ".join([a.value for a in activities]) if activities else "all"
            })
            import json
            content = response.content if hasattr(response, 'content') else response
            if isinstance(content, str):
                # Debug: Print the raw response
                print(f"[TripPlanner] Raw GPT response for day plan: {repr(content[:200])}")
                # Try to extract JSON from the response
                content = content.strip()
                
                # Look for JSON object in the response
                start_idx = content.find('{')
                end_idx = content.rfind('}') + 1
                
                if start_idx != -1 and end_idx > start_idx:
                    json_str = content[start_idx:end_idx]
                    return json.loads(json_str)
                else:
                    print(f"[TripPlanner] No JSON found in response")
                    return {}
            else:
                print(f"[TripPlanner] Unexpected GPT response type for day plan: {type(content)}")
                return {}
        except Exception as e:
            print(f"[TripPlanner] Failed to get GPT day plan: {e}")
            return {}

    async def _create_day_plans(
        self,
        itinerary: Dict[str, Any],
        hotels: List[Hotel],
        start_date: date,
        duration: int,
        activities: Optional[list] = None
    ) -> List[DayPlan]:
        """
        Create detailed day plans from GPT for each day, fallback to city-specific costs if GPT fails, using user activities. Fallback generates 3 diverse activities with realistic costs.
        """
        from models.trip_models import DayPlan, Activity, ActivityType, Location
        import random
        day_plans = []
        hotel = hotels[0] if hotels else None
        city = hotel.name if hotel else ""
        fallback_types = [ActivityType.SIGHTSEEING, ActivityType.FOOD, ActivityType.CULTURE, ActivityType.ADVENTURE, ActivityType.SHOPPING, ActivityType.NIGHTLIFE, ActivityType.NATURE]
        for day_num in range(1, duration + 1):
            current_date = start_date + timedelta(days=day_num - 1)
            gpt_plan = await self._get_gpt_day_plan(city, current_date, activities)
            activities_list = []
            meals = []
            transportation = []
            if gpt_plan and gpt_plan.get("activities") and len(gpt_plan["activities"]) >= 2:
                for act in gpt_plan.get("activities", []):
                    act_type = ActivityType(act.get("type")) if act.get("type") in ActivityType.__members__ else ActivityType.SIGHTSEEING
                    activities_list.append(Activity(
                        name=act.get("name", "Activity"),
                        type=act_type,
                        location=Location(name=act.get("name", "Activity"), address="", latitude=0.0, longitude=0.0),
                        duration=act.get("duration", "2h"),
                        cost=act.get("cost", random.randint(0, 4000)),
                        description=act.get("description", ""),
                        booking_required=False
                    ))
                meals = gpt_plan.get("meals", [])
                transportation = gpt_plan.get("transportation", [])
            else:
                # Fallback: generate 3 diverse activities with realistic costs
                cost_averages = await self._get_city_cost_averages(city)
                meal_cost = cost_averages.get("meal", 800)
                activity_costs = [random.randint(0, 500), random.randint(800, 2000), random.randint(2000, 4000)]
                random.shuffle(fallback_types)
                activities_list = [
                    Activity(
                        name=f"{fallback_types[i].value.title()} Experience",
                        type=fallback_types[i],
                        location=Location(name=fallback_types[i].value.title(), address="", latitude=0.0, longitude=0.0),
                        duration=f"{random.randint(1,3)}h",
                        cost=activity_costs[i],
                        description=f"Enjoy a {fallback_types[i].value} activity in {city}",
                        booking_required=False
                    ) for i in range(3)
                ]
                meals = [
                    {"type": "breakfast", "location": hotel.name if hotel else "Hotel", "cost": meal_cost},
                    {"type": "lunch", "location": "Local Restaurant", "cost": meal_cost + random.randint(-100, 200)},
                    {"type": "dinner", "location": "Fine Dining", "cost": meal_cost + random.randint(200, 1200)}
                ]
                transportation = [
                    {"type": "metro", "cost": random.randint(50, 300), "description": "Local metro pass"}
                ]
            plan = DayPlan(
                day=day_num,
                date=current_date,
                activities=activities_list,
                meals=meals,
                transportation=transportation,
                accommodation=hotel
            )
            day_plans.append(plan)
        return day_plans

    async def _generate_recommendations(
        self,
        destination: str,
        preferences: List[TravelStyle],
        budget: float,
        duration: int
    ) -> List[str]:
        """
        Generate personalized recommendations
        """
        template = """
        Generate 5 personalized travel recommendations for {destination} based on:
        - Travel style: {preferences}
        - Budget: ₹{budget}
        - Duration: {duration} days
        
        Return as a JSON array of strings.
        """
        
        prompt = PromptTemplate(
            template=template,
            input_variables=["destination", "preferences", "budget", "duration"]
        )
        
        chain = LLMChain(llm=self.llm, prompt=prompt)
        
        response = await chain.arun(
            destination=destination,
            preferences=", ".join(preferences) if preferences else "general",
            budget=budget,
            duration=duration
        )
        
        try:
            response_content = response.strip()
            print(f"[TripPlanner] Raw GPT recommendations response: {repr(response_content[:200])}")
            
            # Look for JSON array in the response
            start_idx = response_content.find('[')
            end_idx = response_content.rfind(']') + 1
            
            if start_idx != -1 and end_idx > start_idx:
                json_str = response_content[start_idx:end_idx]
                return json.loads(json_str)
            else:
                print(f"[TripPlanner] No JSON array found in recommendations response")
                return [
                    f"Visit the top attractions in {destination}",
                    "Try local cuisine at recommended restaurants",
                    "Book activities in advance for better prices",
                    "Use public transportation to save money",
                    "Pack according to the weather forecast"
                ]
        except Exception as e:
            print(f"[TripPlanner] Failed to parse recommendations JSON: {e}")
            return [
                f"Visit the top attractions in {destination}",
                "Try local cuisine at recommended restaurants",
                "Book activities in advance for better prices",
                "Use public transportation to save money",
                "Pack according to the weather forecast"
            ]

    def _create_fallback_itinerary(self, destination: str, duration: int) -> Dict[str, Any]:
        """
        Create a basic fallback itinerary if AI generation fails
        """
        return {
            "daily_activities": [
                {
                    "day": day,
                    "morning": [f"Explore {destination}"],
                    "afternoon": [f"Visit local attractions"],
                    "evening": [f"Enjoy local cuisine"],
                    "estimated_cost": 3000
                }
                for day in range(1, duration + 1)
            ],
            "must_visit_places": [f"Top attractions in {destination}"],
            "local_cuisine": ["Local specialties"],
            "cultural_highlights": ["Cultural experiences"],
            "budget_tips": ["Book in advance", "Use public transport", "Try street food"]
        }

    async def enhance_plan_with_realtime_data(self, trip_id: str):
        """
        Enhance trip plan with real-time data (background task)
        """
        if trip_id in self.trips_db:
            trip = self.trips_db[trip_id]
            # Add real-time enhancements here
            # This could include real flight prices, hotel availability, etc.
            pass

    async def get_trip(self, trip_id: str) -> Optional[TripResponse]:
        """
        Get a specific trip by ID
        """
        return self.trips_db.get(trip_id)

    async def get_user_trips(self, user_id: Optional[str] = None) -> List[TripResponse]:
        """
        Get all trips for a user (simplified - returns all trips)
        """
        return list(self.trips_db.values()) 