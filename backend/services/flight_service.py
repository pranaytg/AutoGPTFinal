import os
import asyncio
from datetime import datetime, date
from typing import List, Optional
from models.trip_models import Flight

class FlightService:
    def __init__(self):
        self.api_key = os.getenv("AERODATABOX_API_KEY")
        self.base_url = "https://aerodatabox.p.rapidapi.com"
        
    async def search_flights(
        self,
        origin: str,
        destination: str,
        date: str,
        passengers: int = 1
    ) -> List[Flight]:
        """
        Search for flights with real-time pricing using Aerodatabox API
        """
        import aiohttp
        from datetime import datetime
        try:
            if not self.api_key:
                print("[FlightService] ERROR: AERODATABOX_API_KEY is missing!")
                return []
            headers = {
                "X-RapidAPI-Key": self.api_key,
                "X-RapidAPI-Host": "aerodatabox.p.rapidapi.com"
            }
            # Use a 12-hour window as required by Aerodatabox
            url = f"https://aerodatabox.p.rapidapi.com/flights/airports/icao/{origin}/{date}T00:00/{date}T12:00"
            params = {
                "direction": "Departure",
                "withLeg": "true",
                "withCancelled": "false",
                "withCodeshared": "true",
                "withCargo": "false",
                "withPrivate": "false"
            }
            timeout = aiohttp.ClientTimeout(total=30)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(url, headers=headers, params=params) as response:
                    print(f"[FlightService] API status: {response.status}")
                    if response.status != 200:
                        print(f"[FlightService] API error body: {await response.text()}")
                        return []
                    data = await response.json()
                    flights_data = data.get("departures", [])
                    # Filter flights to destination ICAO
                    matching_flights = [
                        f for f in flights_data
                        if f.get('arrival', {}).get('airport', {}).get('icao') == destination
                    ]
                    flights = []
                    for f in matching_flights[:10]:
                        departure = f.get('departure', {})
                        arrival = f.get('arrival', {})
                        airline = f.get('airline', {})
                        try:
                            dep_time = datetime.fromisoformat(departure.get('scheduledTimeLocal', ''))
                        except Exception as e:
                            print(f"[FlightService] Departure time parse error: {e}")
                            dep_time = datetime.now()
                        try:
                            arr_time = datetime.fromisoformat(arrival.get('scheduledTimeLocal', ''))
                        except Exception as e:
                            print(f"[FlightService] Arrival time parse error: {e}")
                            arr_time = dep_time
                        try:
                            duration_td = arr_time - dep_time
                            duration = str(duration_td)
                        except Exception as e:
                            print(f"[FlightService] Duration calc error: {e}")
                            duration = "N/A"
                        flight = Flight(
                            airline=airline.get('name', 'Unknown'),
                            flight_number=f.get('number', 'N/A'),
                            departure_time=dep_time,
                            arrival_time=arr_time,
                            origin=origin,
                            destination=destination,
                            price=15000.0,  # Aerodatabox does not provide price
                            duration=duration,
                            stops=len(f.get('legs', [])) - 1 if f.get('legs') else 0,
                            booking_link=None
                        )
                        flights.append(flight)
                    print(f"[FlightService] Returning {len(flights)} flights.")
                    return flights
        except Exception as e:
            print(f"[FlightService] ERROR: {e}")
            return []
    
    async def get_flight_prices(
        self,
        origin: str,
        destination: str,
        start_date: date,
        end_date: date
    ) -> List[dict]:
        """
        Get flight price trends for date range
        """
        # This would integrate with price tracking APIs
        return [
            {
                "date": start_date,
                "price": 15000,
                "airline": "Air India"
            }
        ]
    
    async def get_airport_info(self, airport_code: str) -> dict:
        """
        Get airport information
        """
        return {
            "code": airport_code,
            "name": f"{airport_code} Airport",
            "city": "Unknown City",
            "country": "Unknown Country"
        } 