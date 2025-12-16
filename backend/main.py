from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import uvicorn
import os
from dotenv import load_dotenv
import asyncio
import json
from datetime import datetime, timedelta

from services.trip_planner import TripPlanner
from services.flight_service import FlightService
from services.hotel_service import HotelService
from services.budget_service import BudgetService
from services.map_service import MapService
from models.trip_models import TripRequest, TripResponse, FlightSearch, HotelSearch, BudgetBreakdown

load_dotenv()

app = FastAPI(
    title="Omni Trip Planner API",
    description="AI-powered trip planning with interactive maps and real-time data",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001", "http://localhost:3002", "http://127.0.0.1:3000", "http://127.0.0.1:3001", "http://127.0.0.1:3002"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
trip_planner = TripPlanner()
flight_service = FlightService()
hotel_service = HotelService()
budget_service = BudgetService()
map_service = MapService()

@app.get("/")
async def root():
    return {"message": "🚀 Omni Trip Planner API - Your AI Travel Companion"}

@app.post("/api/plan-trip", response_model=TripResponse)
async def plan_trip(request: TripRequest, background_tasks: BackgroundTasks):
    """
    Plan a complete trip with AI-powered recommendations
    """
    try:
        # Generate comprehensive trip plan
        trip_plan = await trip_planner.create_trip_plan(
            destination=request.destination,
            duration=request.duration,
            budget=request.budget,
            preferences=request.preferences,
            travelers=request.travelers,
            origin=request.origin,
            start_date=request.start_date,  # Pass the start_date from request
            accommodation_type=request.accommodation_type,
            activities=request.activities,
            special_requirements=request.special_requirements
        )
        
        # Add background tasks for real-time data
        background_tasks.add_task(trip_planner.enhance_plan_with_realtime_data, trip_plan.id)
        
        return trip_plan
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Trip planning failed: {str(e)}")

@app.get("/api/flights/search")
async def search_flights(
    origin: str,
    destination: str,
    date: str,
    passengers: int = 1
):
    """
    Search for flights with real-time pricing
    """
    try:
        flights = await flight_service.search_flights(
            origin=origin,
            destination=destination,
            date=date,
            passengers=passengers
        )
        return {"flights": flights}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Flight search failed: {str(e)}")

@app.get("/api/hotels/search")
async def search_hotels(
    city: str,
    check_in: str,
    check_out: str,
    guests: int = 1,
    budget_range: Optional[str] = None
):
    """
    Search for hotels with availability and pricing
    """
    try:
        from datetime import datetime
        parsed_check_in = datetime.strptime(check_in, "%Y-%m-%d").date()
        parsed_check_out = datetime.strptime(check_out, "%Y-%m-%d").date()
        hotels = await hotel_service.search_hotels(
            city=city,
            check_in=parsed_check_in,
            check_out=parsed_check_out,
            guests=guests,
            budget_range=budget_range
        )
        return {"hotels": hotels}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Hotel search failed: {str(e)}")

@app.post("/api/budget/calculate")
async def calculate_budget(request: BudgetBreakdown):
    """
    Calculate detailed budget breakdown
    """
    try:
        budget = await budget_service.calculate_budget(
            destination=request.destination,
            duration=request.duration,
            travelers=request.travelers,
            accommodation_type=request.accommodation_type,
            activities=request.activities
        )
        return budget
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Budget calculation failed: {str(e)}")

@app.get("/api/maps/attractions/{city}")
async def get_attractions(city: str, category: Optional[str] = None):
    """
    Get attractions and points of interest for a city
    """
    try:
        attractions = await map_service.get_attractions(city, category)
        return {"attractions": attractions}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch attractions: {str(e)}")

@app.get("/api/maps/route")
async def get_route(
    origin: str,
    destination: str,
    mode: str = "driving"
):
    """
    Get route information between two points
    """
    try:
        route = await map_service.get_route(origin, destination, mode)
        return route
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Route calculation failed: {str(e)}")

@app.get("/api/weather/{city}")
async def get_weather(city: str, date: Optional[str] = None):
    """
    Get weather information for a city
    """
    try:
        from datetime import datetime
        parsed_date = None
        if date:
            try:
                parsed_date = datetime.strptime(date, "%Y-%m-%d").date()
            except Exception:
                parsed_date = None
        weather = await map_service.get_weather(city, parsed_date)
        return weather
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Weather fetch failed: {str(e)}")

@app.get("/api/trips/{trip_id}")
async def get_trip(trip_id: str):
    """
    Get a specific trip by ID
    """
    try:
        trip = await trip_planner.get_trip(trip_id)
        if not trip:
            raise HTTPException(status_code=404, detail="Trip not found")
        return trip
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch trip: {str(e)}")

@app.get("/api/trips")
async def get_user_trips(user_id: Optional[str] = None):
    """
    Get all trips for a user
    """
    try:
        trips = await trip_planner.get_user_trips(user_id)
        return {"trips": trips}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch trips: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    ) 