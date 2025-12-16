#!/usr/bin/env python3
"""
Test hotel API to debug the issue
"""
import asyncio
import sys
import os
from datetime import date, timedelta

# Add backend to path
sys.path.append('backend')

async def test_hotel_api():
    """Test the hotel API directly"""
    print("🏨 Testing Hotel API")
    print("=" * 50)
    
    # Import after adding path
    from services.hotel_service import HotelService
    
    service = HotelService()
    
    # Test hotel search
    print("🔍 Testing hotel search for Moscow:")
    print(f"   Check-in: 2025-07-23")
    print(f"   Check-out: 2025-07-27")
    print(f"   Guests: 2")
    
    hotels = await service.search_hotels(
        city="Moscow",
        check_in=date(2025, 7, 23),
        check_out=date(2025, 7, 27),
        guests=2
    )
    
    if hotels:
        print(f"   ✅ Found {len(hotels)} hotels:")
        for i, hotel in enumerate(hotels[:5], 1):
            print(f"   Hotel {i}: {hotel.name}")
            print(f"     Address: {hotel.address or 'Not available'}")
            print(f"     Price per night: ₹{hotel.price_per_night:,.0f}")
            print(f"     Rating: {hotel.rating}/5")
            print(f"     Amenities: {', '.join(hotel.amenities)}")
            print(f"     Location: {hotel.latitude:.4f}, {hotel.longitude:.4f}")
            print()
    else:
        print("   ❌ No hotels found")
    
    # Test API key
    print(f"🔑 API Key Status:")
    print(f"   RAPIDAPI_KEY: {'✅ Configured' if service.rapidapi_key and service.rapidapi_key != 'your_rapidapi_key_here' else '❌ Missing'}")
    print(f"   BOOKING_API_KEY: {'✅ Configured' if service.booking_api_key and service.booking_api_key != 'your_booking_api_key_here' else '❌ Missing'}")

if __name__ == "__main__":
    asyncio.run(test_hotel_api())
