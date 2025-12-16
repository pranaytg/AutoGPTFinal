#!/usr/bin/env python3
"""
Test the backend API to verify hotel improvements
"""
import requests
import json

def test_backend_hotels():
    """Test the backend API for hotel improvements"""
    print("🏨 Testing Backend Hotel Service")
    print("=" * 50)
    
    # Test data - using Moscow since that's what was in the screenshot
    test_request = {
        "origin": "Delhi",
        "destination": "Moscow", 
        "duration": 5,
        "budget": 100000,
        "preferences": ["luxury"],
        "travelers": 1
    }
    
    try:
        print("🔍 Sending trip request to backend...")
        response = requests.post(
            "http://localhost:8000/api/plan-trip",
            json=test_request,
            timeout=60
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Backend Response Status: {response.status_code}")
            
            # Check hotels
            if 'hotels' in data:
                hotels = data['hotels']
                print(f"🏨 Found {len(hotels)} hotels")
                
                for i, hotel in enumerate(hotels, 1):
                    print(f"\n🏨 Hotel {i}:")
                    print(f"   Name: {hotel.get('name', 'N/A')}")
                    print(f"   Address: {hotel.get('address', 'N/A')}")
                    print(f"   Price: ₹{hotel.get('price_per_night', 'N/A')}/night")
                    print(f"   Rating: {hotel.get('rating', 'N/A')}⭐")
                    # Check improvements (only for first few)
                    if i <= 3:
                        address = hotel.get('address', '')
                        price = hotel.get('price_per_night', 0)
                        rating = hotel.get('rating', 0)
                        
                        if address and address != "Address not available":
                            print(f"   ✅ Address improved: {len(address)} chars")
                        else:
                            print(f"   ❌ Address still missing")
                            
                        if price and price != 3000:
                            print(f"   ✅ Dynamic pricing active: ₹{price}")
                        else:
                            print(f"   ❌ Fixed pricing detected: ₹{price}")
                            
                        if rating and rating > 0:
                            print(f"   ✅ Rating available: {rating}⭐")
                        else:
                            print(f"   ❌ No rating: {rating}⭐")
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

if __name__ == "__main__":
    test_backend_hotels()
