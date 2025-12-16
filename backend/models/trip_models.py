from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, date
from enum import Enum

class AccommodationType(str, Enum):
    HOTEL = "hotel"
    HOSTEL = "hostel"
    APARTMENT = "apartment"
    RESORT = "resort"
    BNB = "bnb"

class DataSource(str, Enum):
    REAL_API = "real_api"
    DEMO_DATA = "demo_data"
    FALLBACK = "fallback"

class TravelStyle(str, Enum):
    BUDGET = "budget"
    LUXURY = "luxury"
    ADVENTURE = "adventure"
    CULTURAL = "cultural"
    RELAXATION = "relaxation"
    FAMILY = "family"

class ActivityType(str, Enum):
    SIGHTSEEING = "sightseeing"
    FOOD = "food"
    ADVENTURE = "adventure"
    CULTURE = "culture"
    SHOPPING = "shopping"
    NIGHTLIFE = "nightlife"
    NATURE = "nature"

class TripRequest(BaseModel):
    origin: Optional[str] = Field(None, description="Origin/current location city")
    destination: str = Field(..., description="Destination city/country")
    duration: int = Field(..., ge=1, le=30, description="Trip duration in days")
    budget: float = Field(..., gt=0, description="Total budget in INR")
    travelers: int = Field(1, ge=1, le=10, description="Number of travelers")
    preferences: List[TravelStyle] = Field(default=[], description="Travel style preferences")
    start_date: Optional[date] = Field(None, description="Preferred start date")
    accommodation_type: Optional[AccommodationType] = Field(None, description="Preferred accommodation type")
    activities: Optional[List[ActivityType]] = Field(default=[], description="Preferred activities")
    special_requirements: Optional[str] = Field(None, description="Special requirements or notes")

class Location(BaseModel):
    name: str
    address: str
    latitude: float
    longitude: float
    rating: Optional[float] = None
    description: Optional[str] = None

class Flight(BaseModel):
    airline: str
    flight_number: str
    departure_time: datetime
    arrival_time: datetime
    origin: str
    destination: str
    price: float
    duration: str
    stops: int
    booking_link: Optional[str] = None

class Hotel(BaseModel):
    name: str
    address: str
    rating: float
    price_per_night: float
    amenities: List[str]
    latitude: float
    longitude: float
    booking_link: Optional[str] = None
    images: List[str] = []
    data_source: DataSource = DataSource.DEMO_DATA

class Activity(BaseModel):
    name: str
    type: ActivityType
    location: Location
    duration: str
    cost: float
    description: str
    booking_required: bool
    booking_link: Optional[str] = None

class DayPlan(BaseModel):
    day: int
    date: date
    activities: List[Activity]
    meals: List[Dict[str, Any]]
    transportation: List[Dict[str, Any]]
    accommodation: Optional[Hotel] = None

class BudgetBreakdown(BaseModel):
    destination: str
    duration: int
    travelers: int
    accommodation_type: AccommodationType
    activities: List[ActivityType]
    
class BudgetItem(BaseModel):
    category: str
    amount: float
    description: str
    currency: str = "INR"

class BudgetSummary(BaseModel):
    total_budget: float
    breakdown: List[BudgetItem]
    currency: str = "INR"
    recommendations: List[str] = []

class WeatherInfo(BaseModel):
    date: date
    temperature: float
    condition: str
    humidity: float
    wind_speed: float
    description: str
    data_source: DataSource = DataSource.DEMO_DATA

class DataSourceSummary(BaseModel):
    hotels_source: DataSource
    weather_source: DataSource
    flights_source: Optional[DataSource] = None

class TripResponse(BaseModel):
    id: str
    destination: str
    duration: int
    total_budget: float
    user_budget: float
    travelers: int
    start_date: date
    end_date: date
    day_plans: List[DayPlan]
    flights: List[Flight]
    hotels: List[Hotel]
    budget_breakdown: BudgetSummary
    weather_forecast: List[WeatherInfo]
    recommendations: List[str]
    data_sources: DataSourceSummary
    created_at: datetime
    status: str = "planned"

class FlightSearch(BaseModel):
    origin: str
    destination: str
    date: date
    passengers: int = 1

class HotelSearch(BaseModel):
    city: str
    check_in: date
    check_out: date
    guests: int = 1
    budget_range: Optional[str] = None

class MapPoint(BaseModel):
    latitude: float
    longitude: float
    name: str
    type: str
    description: Optional[str] = None

class RouteInfo(BaseModel):
    origin: MapPoint
    destination: MapPoint
    distance: str
    duration: str
    mode: str
    waypoints: List[MapPoint] = []
    polyline: Optional[str] = None 