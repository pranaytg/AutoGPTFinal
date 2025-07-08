import os
import asyncio
from datetime import date
from typing import List, Optional
from models.trip_models import Hotel, AccommodationType

class HotelService:
    def __init__(self):
        self.api_key = os.getenv("OPENTRIPMAP_API_KEY")
        
    async def search_hotels(
        self,
        city: str,
        check_in: date,
        check_out: date,
        guests: int = 1,
        budget_range: Optional[str] = None
    ) -> List[Hotel]:
        """
        Search for hotels with availability and pricing using OpenTripMap API
        """
        import aiohttp
        try:
            if not self.api_key:
                print("[HotelService] ERROR: OPENTRIPMAP_API_KEY is missing!")
                return []
            timeout = aiohttp.ClientTimeout(total=30)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                # Step 1: Get city coordinates
                geo_url = "https://api.opentripmap.com/0.1/en/places/geoname"
                geo_params = {"name": city, "apikey": self.api_key}
                async with session.get(geo_url, params=geo_params) as response:
                    print(f"[HotelService] Geo API status: {response.status}")
                    if response.status != 200:
                        print(f"[HotelService] Geo API error body: {await response.text()}")
                        return []
                    geo_data = await response.json()
                    lon, lat = geo_data.get("lon"), geo_data.get("lat")
                    if not lon or not lat:
                        print(f"[HotelService] ERROR: No coordinates found for city {city}")
                        return []
                # Step 2: Search for hotels/accommodations
                hotels_url = "https://api.opentripmap.com/0.1/en/places/radius"
                hotels_params = {
                    "lon": lon,
                    "lat": lat,
                    "radius": 5000,
                    "kinds": "accomodations",
                    "limit": 10,
                    "apikey": self.api_key
                }
                async with session.get(hotels_url, params=hotels_params) as response:
                    print(f"[HotelService] Hotels API status: {response.status}")
                    if response.status != 200:
                        print(f"[HotelService] Hotels API error body: {await response.text()}")
                        return []
                    hotels_data = await response.json()
                    places = hotels_data.get("features", [])
                    hotels = []
                    for place in places:
                        properties = place.get("properties", {})
                        geometry = place.get("geometry", {})
                        coordinates = geometry.get("coordinates", [None, None])
                        name = properties.get("name", "Unnamed Hotel")
                        address = properties.get("address", {}).get("road", "Address not available")
                        rating = float(properties.get("rating", 0.0))
                        price_per_night = 3000.0  # OpenTripMap does not provide price
                        amenities = ["WiFi", "Breakfast", "Parking"]
                        latitude = coordinates[1] if len(coordinates) > 1 and coordinates[1] else 0.0
                        longitude = coordinates[0] if len(coordinates) > 1 and coordinates[0] else 0.0
                        hotel = Hotel(
                            name=name,
                            address=address,
                            rating=rating,
                            price_per_night=price_per_night,
                            amenities=amenities,
                            latitude=latitude,
                            longitude=longitude,
                            booking_link=None,
                            images=[]
                        )
                        hotels.append(hotel)
                    print(f"[HotelService] Returning {len(hotels)} hotels.")
                    return hotels
        except Exception as e:
            print(f"[HotelService] ERROR: {e}")
            return []
    
    async def get_hotel_details(self, hotel_id: str) -> Optional[Hotel]:
        """
        Get detailed information about a specific hotel
        """
        # This would fetch detailed hotel information
        return None
    
    async def check_availability(
        self,
        hotel_id: str,
        check_in: date,
        check_out: date,
        guests: int
    ) -> bool:
        """
        Check hotel availability for specific dates
        """
        # This would check real availability
        return True 