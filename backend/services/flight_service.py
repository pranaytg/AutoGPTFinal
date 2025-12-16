import os
import asyncio
from datetime import datetime, date, timedelta
from typing import List, Optional
from models.trip_models import Flight
import aiohttp

class FlightService:
    def __init__(self):
        self.aerodb_api_key = os.getenv("AERODATABOX_API_KEY")
        self.rapidapi_key = os.getenv("RAPIDAPI_KEY") 
        self.amadeus_api_key = os.getenv("AMADEUS_API_KEY")
        self.skyscanner_api_key = os.getenv("SKYSCANNER_API_KEY")
        
    async def search_flights(
        self,
        origin: str,
        destination: str,
        date: str,
        passengers: int = 1
    ) -> List[Flight]:
        """
        Dual API flight search with fallback support
        """
        # Try primary API first (AeroDataBox)
        flights = await self._search_aerodb_primary(origin, destination, date, passengers)
        if flights:
            return flights
            
        # Fallback to Amadeus API
        flights = await self._search_amadeus_secondary(origin, destination, date, passengers)
        if flights:
            return flights
            
        # Final fallback to Skyscanner
        flights = await self._search_skyscanner_fallback(origin, destination, date, passengers)
        if flights:
            return flights
            
        # If all APIs fail, return estimated data
        return self._generate_estimated_flights(origin, destination, date, passengers)
        
    async def _search_aerodb_primary(self, origin: str, destination: str, date: str, passengers: int) -> List[Flight]:
        """Primary flight search using AeroDataBox API"""
        try:
            if not self.aerodb_api_key:
                print("[FlightService] AeroDataBox API key missing")
                return []
                
            headers = {
                "X-RapidAPI-Key": self.aerodb_api_key,
                "X-RapidAPI-Host": "aerodatabox.p.rapidapi.com"
            }
            
            # Convert IATA to ICAO
            origin_icao = self._convert_to_icao(origin)
            dest_icao = self._convert_to_icao(destination)
            
            url = f"https://aerodatabox.p.rapidapi.com/flights/airports/icao/{origin_icao}/{date}T00:00/{date}T12:00"
            params = {
                "direction": "Departure",
                "withLeg": "true",
                "withCancelled": "false",
                "withCodeshared": "true",
                "withCargo": "false",
                "withPrivate": "false"
            }
            
            timeout = aiohttp.ClientTimeout(total=20)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(url, headers=headers, params=params) as response:
                    if response.status != 200:
                        print(f"[FlightService] AeroDataBox API error: {response.status}")
                        return []
                        
                    data = await response.json()
                    flights_data = data.get("departures", [])
                    
                    # Filter flights to destination
                    matching_flights = [
                        f for f in flights_data
                        if f.get('arrival', {}).get('airport', {}).get('icao') == dest_icao
                    ]
                    
                    flights = []
                    for f in matching_flights[:10]:
                        try:
                            flight = self._parse_aerodb_flight(f, origin, destination)
                            if flight:
                                flights.append(flight)
                        except Exception as e:
                            print(f"[FlightService] Error parsing flight: {e}")
                            continue
                            
                    print(f"[FlightService] AeroDataBox returned {len(flights)} flights")
                    return flights
                    
        except Exception as e:
            print(f"[FlightService] AeroDataBox API failed: {e}")
            return []
            
    async def _search_amadeus_secondary(self, origin: str, destination: str, date: str, passengers: int) -> List[Flight]:
        """Secondary flight search using Amadeus API"""
        try:
            api_key = self.rapidapi_key or self.amadeus_api_key
            if not api_key:
                print("[FlightService] Amadeus API key missing")
                return []
                
            headers = {
                "X-RapidAPI-Key": api_key,
                "X-RapidAPI-Host": "amadeus-api-uat.p.rapidapi.com"
            }
            
            url = "https://amadeus-api-uat.p.rapidapi.com/v2/shopping/flight-offers"
            params = {
                "originLocationCode": origin,
                "destinationLocationCode": destination,
                "departureDate": date,
                "adults": str(passengers),
                "max": "10"
            }
            
            timeout = aiohttp.ClientTimeout(total=20)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(url, headers=headers, params=params) as response:
                    if response.status != 200:
                        print(f"[FlightService] Amadeus API error: {response.status}")
                        return []
                        
                    data = await response.json()
                    flights_data = data.get("data", [])
                    
                    flights = []
                    for flight_offer in flights_data[:10]:
                        try:
                            flight = self._parse_amadeus_flight(flight_offer, origin, destination)
                            if flight:
                                flights.append(flight)
                        except Exception as e:
                            print(f"[FlightService] Error parsing Amadeus flight: {e}")
                            continue
                            
                    print(f"[FlightService] Amadeus returned {len(flights)} flights")
                    return flights
                    
        except Exception as e:
            print(f"[FlightService] Amadeus API failed: {e}")
            return []
            
    async def _search_skyscanner_fallback(self, origin: str, destination: str, date: str, passengers: int) -> List[Flight]:
        """Fallback flight search using Skyscanner API"""
        try:
            if not self.skyscanner_api_key:
                print("[FlightService] Skyscanner API key missing")
                return []
                
            headers = {
                "X-RapidAPI-Key": self.skyscanner_api_key,
                "X-RapidAPI-Host": "skyscanner-api.p.rapidapi.com"
            }
            
            url = "https://skyscanner-api.p.rapidapi.com/v3/flights/live/search/synced"
            params = {
                "fromEntityId": origin,
                "toEntityId": destination,
                "departDate": date,
                "adults": str(passengers)
            }
            
            timeout = aiohttp.ClientTimeout(total=20)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(url, headers=headers, params=params) as response:
                    if response.status != 200:
                        print(f"[FlightService] Skyscanner API error: {response.status}")
                        return []
                        
                    data = await response.json()
                    flights_data = data.get("content", {}).get("results", {}).get("flights", [])
                    
                    flights = []
                    for flight_data in flights_data[:10]:
                        try:
                            flight = self._parse_skyscanner_flight(flight_data, origin, destination)
                            if flight:
                                flights.append(flight)
                        except Exception as e:
                            print(f"[FlightService] Error parsing Skyscanner flight: {e}")
                            continue
                            
                    print(f"[FlightService] Skyscanner returned {len(flights)} flights")
                    return flights
                    
        except Exception as e:
            print(f"[FlightService] Skyscanner API failed: {e}")
            return []
            
    def _convert_to_icao(self, iata_code: str) -> str:
        """Convert IATA codes to ICAO codes"""
        iata_to_icao = {
            "DEL": "VIDP", "BOM": "VABB", "BLR": "VOBL", "MAA": "VOMM",
            "CCU": "VECC", "HYD": "VOHS", "AMD": "VAAH", "COK": "VOCI",
            "GOI": "VAGO", "JAI": "VIJP", "LKO": "VILK", "IXC": "VICG",
            "NYC": "KJFK", "JFK": "KJFK", "LGA": "KLGA", "EWR": "KEWR",
            "LAX": "KLAX", "ORD": "KORD", "ATL": "KATL", "DFW": "KDFW",
            "DEN": "KDEN", "SFO": "KSFO", "SEA": "KSEA", "LAS": "KLAS"
        }
        return iata_to_icao.get(iata_code.upper(), iata_code)
        
    def _parse_aerodb_flight(self, flight_data: dict, origin: str, destination: str) -> Optional[Flight]:
        """Parse AeroDataBox flight data"""
        try:
            departure = flight_data.get('departure', {})
            arrival = flight_data.get('arrival', {})
            airline = flight_data.get('airline', {})
            
            # Handle correct API time format
            dep_time_data = departure.get('scheduledTime', {})
            arr_time_data = arrival.get('scheduledTime', {})
            
            dep_time_str = dep_time_data.get('local') if dep_time_data else None
            arr_time_str = arr_time_data.get('local') if arr_time_data else None
            
            # Parse times
            if dep_time_str:
                # Remove timezone info for parsing
                time_str = dep_time_str.split('+')[0] if '+' in dep_time_str else dep_time_str.split('-')[0]
                dep_time = datetime.fromisoformat(time_str.replace('Z', ''))
            else:
                dep_time = datetime.now()
                
            if arr_time_str:
                # Remove timezone info for parsing
                time_str = arr_time_str.split('+')[0] if '+' in arr_time_str else arr_time_str.split('-')[0]
                arr_time = datetime.fromisoformat(time_str.replace('Z', ''))
            else:
                arr_time = dep_time + timedelta(hours=3)  # Default 3 hour flight
            
            duration = str(arr_time - dep_time)
            price = self._estimate_price(origin, destination)
            
            return Flight(
                airline=airline.get('name', 'Unknown'),
                flight_number=flight_data.get('number', 'N/A'),
                departure_time=dep_time,
                arrival_time=arr_time,
                origin=origin,
                destination=destination,
                price=price,
                duration=duration,
                stops=len(flight_data.get('legs', [])) - 1 if flight_data.get('legs') else 0,
                booking_link=None
            )
        except Exception as e:
            print(f"Error parsing AeroDataBox flight: {e}")
            return None
            
    def _parse_amadeus_flight(self, flight_offer: dict, origin: str, destination: str) -> Optional[Flight]:
        """Parse Amadeus flight data"""
        try:
            itineraries = flight_offer.get("itineraries", [])
            price_data = flight_offer.get("price", {})
            
            if not itineraries:
                return None
                
            segments = itineraries[0].get("segments", [])
            if not segments:
                return None
                
            segment = segments[0]
            departure = segment.get("departure", {})
            arrival = segment.get("arrival", {})
            
            dep_time = datetime.fromisoformat(departure.get('at', ''))
            arr_time = datetime.fromisoformat(arrival.get('at', ''))
            
            duration = str(arr_time - dep_time)
            price = float(price_data.get('total', 0)) * 83  # Convert EUR to INR roughly
            
            return Flight(
                airline=segment.get('carrierCode', 'Unknown'),
                flight_number=segment.get('number', 'N/A'),
                departure_time=dep_time,
                arrival_time=arr_time,
                origin=origin,
                destination=destination,
                price=price,
                duration=duration,
                stops=len(segments) - 1,
                booking_link=None
            )
        except Exception as e:
            print(f"Error parsing Amadeus flight: {e}")
            return None
            
    def _parse_skyscanner_flight(self, flight_data: dict, origin: str, destination: str) -> Optional[Flight]:
        """Parse Skyscanner flight data"""
        try:
            legs = flight_data.get("legs", [])
            price_data = flight_data.get("price", {})
            
            if not legs:
                return None
                
            leg = legs[0]
            carriers = leg.get("carriers", {}).get("marketing", [])
            carrier_name = carriers[0].get("name", "Unknown") if carriers else "Unknown"
            
            # Skyscanner times might be in different format, handle carefully
            dep_time = datetime.now()  # Fallback
            arr_time = datetime.now()  # Fallback
            
            duration = str(arr_time - dep_time)
            price = self._estimate_price(origin, destination)
            
            return Flight(
                airline=carrier_name,
                flight_number="N/A",
                departure_time=dep_time,
                arrival_time=arr_time,
                origin=origin,
                destination=destination,
                price=price,
                duration=duration,
                stops=0,
                booking_link=None
            )
        except Exception as e:
            print(f"Error parsing Skyscanner flight: {e}")
            return None
            
    def _estimate_price(self, origin: str, destination: str) -> float:
        """Estimate flight price based on route"""
        domestic_routes = ["DEL-BOM", "BOM-DEL", "DEL-BLR", "BLR-DEL", "BOM-BLR", "BLR-BOM"]
        route = f"{origin}-{destination}"
        
        if route in domestic_routes:
            return 12000.0
        elif any(code in ["NYC", "JFK", "LAX", "SFO"] for code in [origin, destination]):
            return 65000.0
        elif any(code in ["LHR", "CDG", "FRA"] for code in [origin, destination]):
            return 55000.0
        elif any(code in ["SIN", "BKK", "KUL"] for code in [origin, destination]):
            return 35000.0
        else:
            return 40000.0
            
    def _generate_estimated_flights(self, origin: str, destination: str, date: str, passengers: int) -> List[Flight]:
        """Generate estimated flight data when all APIs fail"""
        base_price = self._estimate_price(origin, destination)
        
        # Parse the requested date
        try:
            from datetime import datetime
            requested_date = datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            # Fallback to current date if parsing fails
            requested_date = datetime.now()
        
        flights = [
            Flight(
                airline="Air India",
                flight_number="AI202",
                departure_time=requested_date.replace(hour=8, minute=30),
                arrival_time=requested_date.replace(hour=11, minute=45),
                origin=origin,
                destination=destination,
                price=base_price,
                duration="3h 15m",
                stops=0,
                booking_link=None
            ),
            Flight(
                airline="IndiGo",
                flight_number="6E301",
                departure_time=requested_date.replace(hour=14, minute=15),
                arrival_time=requested_date.replace(hour=17, minute=30),
                origin=origin,
                destination=destination,
                price=base_price * 0.9,
                duration="3h 15m",
                stops=0,
                booking_link=None
            ),
            Flight(
                airline="SpiceJet",
                flight_number="SG405",
                departure_time=requested_date.replace(hour=19, minute=0),
                arrival_time=requested_date.replace(hour=22, minute=15),
                origin=origin,
                destination=destination,
                price=base_price * 0.85,
                duration="3h 15m",
                stops=0,
                booking_link=None
            )
        ]
        
        return flights
    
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