#!/usr/bin/env python3
"""
Simple test script to verify backend functionality without API keys
"""

import os
import sys
import asyncio
from datetime import date

# Add backend to path
sys.path.append('backend')

# Set a dummy API key for testing
os.environ['OPENAI_API_KEY'] = 'sk-test-key-for-demo'

async def test_backend():
    """Test basic backend functionality"""
    
    print("🧪 Testing Omni Backend...")
    print("=" * 40)
    
    try:
        # Test imports
        print("📦 Testing imports...")
        from backend.models.trip_models import TripRequest, TravelStyle, AccommodationType, ActivityType
        from backend.services.trip_planner import TripPlanner
        from backend.services.budget_service import BudgetService
        from backend.services.flight_service import FlightService
        from backend.services.hotel_service import HotelService
        print("✅ All imports successful!")
        
        # Test budget service (doesn't require API keys)
        print("\n💰 Testing budget service...")
        budget_service = BudgetService()
        budget = await budget_service.calculate_budget(
            destination="Japan",
            duration=5,
            travelers=2,
            accommodation_type=AccommodationType.HOTEL,
            activities=[ActivityType.SIGHTSEEING, ActivityType.FOOD]
        )
        print(f"✅ Budget calculated: ₹{budget.total_budget:,}")
        
        # Test flight service (simulated data)
        print("\n✈️ Testing flight service...")
        flight_service = FlightService()
        flights = await flight_service.search_flights(
            origin="DEL",
            destination="NRT",
            date="2024-07-15",
            passengers=2
        )
        print(f"✅ Found {len(flights)} flights")
        
        # Test hotel service (simulated data)
        print("\n🏨 Testing hotel service...")
        hotel_service = HotelService()
        hotels = await hotel_service.search_hotels(
            city="Tokyo",
            check_in=date(2024, 7, 15),
            check_out=date(2024, 7, 20),
            guests=2
        )
        print(f"✅ Found {len(hotels)} hotels")
        
        print("\n🎉 Backend test completed successfully!")
        print("=" * 40)
        print("💡 The backend is working correctly!")
        print("   You can now start the full application.")
        
    except Exception as e:
        print(f"❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == "__main__":
    success = asyncio.run(test_backend())
    if success:
        print("\n🚀 Ready to start the application!")
        print("   Run: cd backend && python main.py")
    else:
        print("\n🔧 Please fix the errors before starting.") 