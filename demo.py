#!/usr/bin/env python3
"""
Demo script for Omni Trip Planner
This script demonstrates the trip planning functionality with sample data.
"""

import asyncio
import json
from datetime import date, timedelta
from backend.services.trip_planner import TripPlanner
from backend.models.trip_models import TripRequest, TravelStyle, AccommodationType, ActivityType

async def demo_trip_planning():
    """Demonstrate trip planning functionality"""
    
    print("🚀 Omni Trip Planner Demo")
    print("=" * 50)
    
    # Initialize trip planner
    trip_planner = TripPlanner()
    
    # Sample trip requests
    demo_requests = [
        {
            "name": "Budget Japan Trip",
            "request": TripRequest(
                destination="Japan",
                duration=5,
                budget=50000,
                travelers=2,
                preferences=[TravelStyle.BUDGET, TravelStyle.CULTURAL],
                accommodation_type=AccommodationType.HOSTEL,
                activities=[ActivityType.SIGHTSEEING, ActivityType.FOOD],
                start_date=None,
                special_requirements=None
            )
        },
        {
            "name": "Luxury Singapore Trip",
            "request": TripRequest(
                destination="Singapore",
                duration=7,
                budget=100000,
                travelers=2,
                preferences=[TravelStyle.LUXURY, TravelStyle.CULTURAL],
                accommodation_type=AccommodationType.RESORT,
                activities=[ActivityType.FOOD, ActivityType.SHOPPING, ActivityType.CULTURE],
                start_date=None,
                special_requirements=None
            )
        },
        {
            "name": "Adventure Thailand Trip",
            "request": TripRequest(
                destination="Thailand",
                duration=6,
                budget=35000,
                travelers=3,
                preferences=[TravelStyle.ADVENTURE, TravelStyle.CULTURAL],
                accommodation_type=AccommodationType.HOTEL,
                activities=[ActivityType.ADVENTURE, ActivityType.NATURE, ActivityType.FOOD],
                start_date=None,
                special_requirements=None
            )
        }
    ]
    
    for demo in demo_requests:
        print(f"\n📋 Planning: {demo['name']}")
        print("-" * 30)
        
        try:
            # Create trip plan
            trip_plan = await trip_planner.create_trip_plan(
                destination=demo['request'].destination,
                duration=demo['request'].duration,
                budget=demo['request'].budget,
                preferences=demo['request'].preferences,
                travelers=demo['request'].travelers,
                accommodation_type=demo['request'].accommodation_type,
                activities=demo['request'].activities
            )
            
            # Display results
            print(f"✅ Trip planned successfully!")
            print(f"📍 Destination: {trip_plan.destination}")
            print(f"📅 Duration: {trip_plan.duration} days")
            print(f"💰 Budget: ₹{trip_plan.total_budget:,}")
            print(f"👥 Travelers: {trip_plan.travelers}")
            print(f"🏨 Hotels: {len(trip_plan.hotels)} options")
            print(f"✈️ Flights: {len(trip_plan.flights)} options")
            print(f"🎯 Activities: {sum(len(day.activities) for day in trip_plan.day_plans)} total")
            
            # Show budget breakdown
            print(f"\n💰 Budget Breakdown:")
            for item in trip_plan.budget_breakdown.breakdown:
                print(f"   • {item.category}: ₹{item.amount:,}")
            
            # Show top recommendations
            print(f"\n💡 Top Recommendations:")
            for i, rec in enumerate(trip_plan.recommendations[:3], 1):
                print(f"   {i}. {rec}")
                
        except Exception as e:
            print(f"❌ Error planning trip: {e}")
    
    print(f"\n🎉 Demo completed!")
    print("=" * 50)

def demo_budget_calculation():
    """Demonstrate budget calculation functionality"""
    
    print("\n💰 Budget Calculation Demo")
    print("=" * 50)
    
    from backend.services.budget_service import BudgetService
    
    budget_service = BudgetService()
    
    # Test budget calculations
    destinations = ["Japan", "Thailand", "Singapore"]
    
    for dest in destinations:
        print(f"\n📍 {dest} Budget Example:")
        print("-" * 20)
        
        # Calculate budget for different scenarios
        scenarios = [
            ("Budget", AccommodationType.HOSTEL, [ActivityType.SIGHTSEEING]),
            ("Mid-range", AccommodationType.HOTEL, [ActivityType.CULTURE, ActivityType.FOOD]),
            ("Luxury", AccommodationType.RESORT, [ActivityType.CULTURE, ActivityType.ADVENTURE])
        ]
        
        for style, acc_type, activities in scenarios:
            try:
                budget = asyncio.run(budget_service.calculate_budget(
                    destination=dest,
                    duration=5,
                    travelers=2,
                    accommodation_type=acc_type,
                    activities=activities
                ))
                
                print(f"   {style}: ₹{budget.total_budget:,}")
                
            except Exception as e:
                print(f"   {style}: Error - {e}")

def demo_flight_search():
    """Demonstrate flight search functionality"""
    
    print("\n✈️ Flight Search Demo")
    print("=" * 50)
    
    from backend.services.flight_service import FlightService
    
    flight_service = FlightService()
    
    # Test flight searches
    routes = [
        ("DEL", "NRT", "2024-07-15"),  # Delhi to Tokyo
        ("BOM", "BKK", "2024-08-01"),  # Mumbai to Bangkok
        ("BLR", "SIN", "2024-09-10"),  # Bangalore to Singapore
    ]
    
    for origin, dest, date in routes:
        print(f"\n🛫 {origin} → {dest} on {date}")
        print("-" * 30)
        
        try:
            flights = asyncio.run(flight_service.search_flights(
                origin=origin,
                destination=dest,
                date=date,
                passengers=2
            ))
            
            for i, flight in enumerate(flights[:3], 1):
                print(f"   {i}. {flight.airline} {flight.flight_number}")
                print(f"      {flight.departure_time} → {flight.arrival_time}")
                print(f"      Duration: {flight.duration}, Price: ₹{flight.price:,}")
                
        except Exception as e:
            print(f"   Error: {e}")

def main():
    """Run all demos"""
    
    print("🎯 Omni Trip Planner - Complete Demo")
    print("=" * 60)
    
    # Run trip planning demo
    asyncio.run(demo_trip_planning())
    
    # Run budget calculation demo
    demo_budget_calculation()
    
    # Run flight search demo
    demo_flight_search()
    
    print(f"\n🎊 All demos completed successfully!")
    print("=" * 60)
    print("💡 To run the full application:")
    print("   1. Set up your .env file with API keys")
    print("   2. Run: python backend/main.py")
    print("   3. In another terminal: cd frontend && npm run dev")
    print("   4. Visit: http://localhost:3000")

if __name__ == "__main__":
    main() 