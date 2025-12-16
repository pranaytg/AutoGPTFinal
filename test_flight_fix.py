#!/usr/bin/env python3
"""
Test script to verify the dual API flight search functionality
"""
import asyncio
import os
from dotenv import load_dotenv
from agent.tools import search_flights_aerodb

# Load environment variables
load_dotenv()

async def test_flight_search():
    """Test the flight search with various routes"""
    
    print("🛫 Testing Dual API Flight Search System")
    print("=" * 50)
    
    # Test routes
    test_routes = [
        "DEL BOM 2025-08-25",  # Domestic India
        "JFK LAX 2025-08-25",  # US Domestic
        "DEL JFK 2025-08-25",  # International
        "BLR SIN 2025-08-25",  # Asia route
    ]
    
    for route in test_routes:
        print(f"\n🔍 Testing route: {route}")
        print("-" * 30)
        
        try:
            result = await search_flights_aerodb(route)
            print(result)
        except Exception as e:
            print(f"❌ Error: {e}")
        
        print("\n" + "="*50)

def check_api_keys():
    """Check which API keys are configured"""
    print("🔑 API Key Status:")
    print("-" * 20)
    
    keys = {
        "AERODATABOX_API_KEY": os.getenv("AERODATABOX_API_KEY"),
        "RAPIDAPI_KEY": os.getenv("RAPIDAPI_KEY"),
        "AMADEUS_API_KEY": os.getenv("AMADEUS_API_KEY"),
        "SKYSCANNER_API_KEY": os.getenv("SKYSCANNER_API_KEY"),
    }
    
    for key_name, key_value in keys.items():
        status = "✅ Configured" if key_value and key_value != "your_" + key_name.lower() + "_here" else "❌ Missing"
        print(f"{key_name}: {status}")
    
    print()

if __name__ == "__main__":
    check_api_keys()
    asyncio.run(test_flight_search())
