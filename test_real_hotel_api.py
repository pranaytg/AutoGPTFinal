#!/usr/bin/env python3
"""
Test the new REAL hotel booking API implementation
"""
import requests
import json

def test_real_hotel_api():
    """Test the backend API with real hotel booking integration"""
    print("🏨 Testing REAL Hotel Booking API Integration")
    print("=" * 60)
    
    # Test data
    test_request = {
        "origin": "Delhi",
        "destination": "Bangkok",  # Popular destination with good hotel data
        "duration": 3,
        "budget": 50000,
        "preferences": ["luxury"],
        "travelers": 2
    }
    
    try:
        print("🔍 Sending trip request for Bangkok (real hotel data expected)...")
        response = requests.post(
            "http://localhost:8000/api/plan-trip",
            json=test_request,
            timeout=90  # Longer timeout for real API calls
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Backend Response Status: {response.status_code}")
            
            # Check hotels
            if 'hotels' in data and len(data['hotels']) > 0:
                hotels = data['hotels']
                print(f"🏨 Found {len(hotels)} hotels")
                
                # Check if we got REAL hotel data
                real_data_indicators = 0
                
                for i, hotel in enumerate(hotels[:5], 1):
                    print(f"\n🏨 Hotel {i}:")
                    name = hotel.get('name', 'N/A')
                    address = hotel.get('address', 'N/A') 
                    price = hotel.get('price_per_night', 0)
                    rating = hotel.get('rating', 0)
                    booking_link = hotel.get('booking_link', '')
                    
                    print(f"   Name: {name}")
                    print(f"   Address: {address}")
                    print(f"   Price: ₹{price}/night")
                    print(f"   Rating: {rating}⭐")
                    
                    # Check for real data indicators
                    if booking_link and 'booking.com' in booking_link:
                        print(f"   ✅ Real booking link: booking.com")
                        real_data_indicators += 1
                    
                    if price > 0 and price != 3000 and '.' not in str(price):
                        print(f"   ✅ Real pricing data")
                        real_data_indicators += 1
                    
                    if rating > 0 and rating != int(rating):
                        print(f"   ✅ Real rating data")
                        real_data_indicators += 1
                    
                    if address and len(address) > 20 and 'Bangkok' in address:
                        print(f"   ✅ Detailed real address")
                        real_data_indicators += 1
                
                # Summary
                print(f"\n📊 REAL DATA ASSESSMENT:")
                if real_data_indicators >= 8:
                    print(f"   🎉 EXCELLENT: {real_data_indicators} real data indicators found!")
                    print(f"   ✅ Successfully using real hotel booking APIs")
                elif real_data_indicators >= 4:
                    print(f"   ⚠️  PARTIAL: {real_data_indicators} real data indicators")
                    print(f"   💡 Some real data, may need RapidAPI key")
                else:
                    print(f"   ❌ LIMITED: {real_data_indicators} real data indicators")
                    print(f"   💡 Still using fallback/mock data")
                    print(f"   🔑 Add RAPIDAPI_KEY to .env for real Booking.com data")
                
            else:
                print("❌ No hotels found in response")
                
        else:
            print(f"❌ Backend Error: {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to backend (http://localhost:8000)")
        print("💡 Make sure the backend is running")
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")

    print(f"\n🔑 TO GET REAL DATA:")
    print(f"   1. Sign up at https://rapidapi.com")
    print(f"   2. Subscribe to 'Booking.com' API (free tier available)")
    print(f"   3. Add your RapidAPI key to .env: RAPIDAPI_KEY=your_key_here")
    print(f"   4. Restart backend and test again")

if __name__ == "__main__":
    test_real_hotel_api()
