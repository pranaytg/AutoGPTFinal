import os
import asyncio
import aiohttp
from typing import List, Dict, Any, Optional
from datetime import date, datetime
from models.trip_models import Location, MapPoint, RouteInfo, WeatherInfo, DataSource
from datetime import date as dt_date

class MapService:
    def __init__(self):
        self.opentripmap_key = os.getenv("OPENTRIPMAP_API_KEY")
        self.openweather_key = os.getenv("OPENWEATHER_API_KEY")
        self.google_maps_key = os.getenv("GOOGLE_MAPS_API_KEY")
        
    async def get_attractions(
        self,
        city: str,
        category: Optional[str] = None
    ) -> List[Location]:
        """
        Get real attractions and points of interest for a city using OpenTripMap API
        """
        try:
            if not self.opentripmap_key:
                return []
            
            # First get city coordinates
            geo_url = "https://api.opentripmap.com/0.1/en/places/geoname"
            geo_params = {"name": city, "apikey": self.opentripmap_key}
            
            async with aiohttp.ClientSession() as session:
                async with session.get(geo_url, params=geo_params) as response:
                    if response.status != 200:
                        return []
                    
                    geo_data = await response.json()
                    lon, lat = geo_data.get("lon"), geo_data.get("lat")
                    
                    if not lon or not lat:
                        return []
                
                # Search for attractions
                attractions_url = "https://api.opentripmap.com/0.1/en/places/radius"
                attractions_params = {
                    "lon": lon,
                    "lat": lat,
                    "radius": 10000,  # 10km radius
                    "kinds": "cultural,historic,architecture,interesting_places,museums,amusements",
                    "limit": 20,
                    "apikey": self.opentripmap_key
                }
                
                async with session.get(attractions_url, params=attractions_params) as response:
                    if response.status != 200:
                        return []
                    
                    attractions_data = await response.json()
                    features = attractions_data.get("features", [])
                    
                    if not features:
                        return []
                    
                    # Convert to Location objects
                    locations = []
                    for feature in features[:15]:  # Limit to 15 attractions
                        properties = feature.get("properties", {})
                        geometry = feature.get("geometry", {})
                        coordinates = geometry.get("coordinates", [])
                        
                        if len(coordinates) >= 2:
                            location = Location(
                                name=properties.get("name", "Unnamed Attraction"),
                                address=properties.get("address", {}).get("road", f"{city}"),
                                latitude=coordinates[1],
                                longitude=coordinates[0],
                                rating=properties.get("rating", 4.0),
                                description=properties.get("kinds", "attraction").replace("_", " ").title()
                            )
                            locations.append(location)
                    
                    return locations
                    
        except asyncio.TimeoutError:
            return []
        except Exception as e:
            print(f"Error fetching attractions: {e}")
            return []
    
    async def get_route(
        self,
        origin: str,
        destination: str,
        mode: str = "driving"
    ) -> Optional[RouteInfo]:
        """
        Get real route information between two points using Google Maps API
        """
        try:
            if not self.google_maps_key:
                # Fallback to basic route calculation
                return await self._get_basic_route(origin, destination, mode)
            
            # Use Google Maps Directions API
            url = "https://maps.googleapis.com/maps/api/directions/json"
            params = {
                "origin": origin,
                "destination": destination,
                "mode": mode,
                "key": self.google_maps_key
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status != 200:
                        return await self._get_basic_route(origin, destination, mode)
                    
                    data = await response.json()
                    
                    if data.get("status") != "OK" or not data.get("routes"):
                        return await self._get_basic_route(origin, destination, mode)
                    
                    route = data["routes"][0]
                    leg = route["legs"][0]
                    
                    # Extract route points
                    polyline = route.get("overview_polyline", {}).get("points", "")
                    
                    # Create route info
                    origin_point = MapPoint(
                        latitude=leg["start_location"]["lat"],
                        longitude=leg["start_location"]["lng"],
                        name=origin,
                        type="origin"
                    )
                    
                    destination_point = MapPoint(
                        latitude=leg["end_location"]["lat"],
                        longitude=leg["end_location"]["lng"],
                        name=destination,
                        type="destination"
                    )
                    
                    return RouteInfo(
                        origin=origin_point,
                        destination=destination_point,
                        distance=leg["distance"]["text"],
                        duration=leg["duration"]["text"],
                        mode=mode,
                        waypoints=[],
                        polyline=polyline
                    )
                    
        except asyncio.TimeoutError:
            return await self._get_basic_route(origin, destination, mode)
        except Exception as e:
            print(f"Error calculating route: {e}")
            return await self._get_basic_route(origin, destination, mode)
    
    async def _get_basic_route(
        self,
        origin: str,
        destination: str,
        mode: str
    ) -> Optional[RouteInfo]:
        """
        Basic route calculation when Google Maps API is not available
        """
        try:
            # Get coordinates for origin and destination
            origin_coords = await self._get_coordinates(origin)
            dest_coords = await self._get_coordinates(destination)
            
            if not origin_coords or not dest_coords:
                return None
            
            # Calculate basic distance (simplified)
            import math
            lat1, lon1 = origin_coords
            lat2, lon2 = dest_coords
            
            # Haversine formula for distance
            R = 6371  # Earth's radius in km
            dlat = math.radians(lat2 - lat1)
            dlon = math.radians(lon2 - lon1)
            a = (math.sin(dlat/2) * math.sin(dlat/2) +
                 math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
                 math.sin(dlon/2) * math.sin(dlon/2))
            c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
            distance_km = R * c
            
            # Estimate duration based on mode
            speed_kmh = {"driving": 50, "walking": 5, "transit": 30, "bicycling": 15}
            duration_hours = distance_km / speed_kmh.get(mode, 50)
            
            origin_point = MapPoint(
                latitude=lat1,
                longitude=lon1,
                name=origin,
                type="origin"
            )
            
            destination_point = MapPoint(
                latitude=lat2,
                longitude=lon2,
                name=destination,
                type="destination"
            )
            
            return RouteInfo(
                origin=origin_point,
                destination=destination_point,
                distance=f"{distance_km:.1f} km",
                duration=f"{duration_hours:.1f} hours",
                mode=mode,
                waypoints=[],
                polyline=None
            )
            
        except Exception as e:
            print(f"Error in basic route calculation: {e}")
            return None
    
    async def _get_coordinates(self, location: str) -> Optional[tuple]:
        """
        Get coordinates for a location using OpenTripMap geocoding
        """
        try:
            if not self.opentripmap_key:
                return None
            
            url = "https://api.opentripmap.com/0.1/en/places/geoname"
            params = {"name": location, "apikey": self.opentripmap_key}
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status != 200:
                        return None
                    
                    data = await response.json()
                    lon, lat = data.get("lon"), data.get("lat")
                    
                    if lon and lat:
                        return (lat, lon)
                    return None
                    
        except Exception as e:
            print(f"Error getting coordinates for {location}: {e}")
            return None
    
    async def get_weather(
        self,
        city: str,
        date: Optional[date] = None
    ) -> WeatherInfo:
        """
        Get real weather information using OpenWeatherMap API
        """
        import aiohttp
        try:
            if not self.openweather_key:
                print("[MapService] ERROR: OPENWEATHER_API_KEY is missing!")
                return self._get_fallback_weather(city, date)
            url = "http://api.openweathermap.org/data/2.5/weather"
            params = {
                "q": city,
                "appid": self.openweather_key,
                "units": "metric"
            }
            timeout = aiohttp.ClientTimeout(total=30)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(url, params=params) as response:
                    print(f"[MapService] Weather API status: {response.status}")
                    if response.status != 200:
                        print(f"[MapService] Weather API error body: {await response.text()}")
                        return self._get_fallback_weather(city, date)
                    data = await response.json()
                    main = data.get("main", {})
                    weather = data.get("weather", [{}])[0]
                    wind = data.get("wind", {})
                    return WeatherInfo(
                        date=date if date is not None else dt_date.today(),
                        temperature=main.get("temp", 20.0),
                        condition=weather.get("description", "Unknown"),
                        humidity=main.get("humidity", 60.0),
                        wind_speed=wind.get("speed", 10.0),
                        description=f"Weather in {city}: {weather.get('description', 'Unknown')}",
                        data_source=DataSource.REAL_API
                    )
        except Exception as e:
            print(f"[MapService] ERROR fetching weather: {e}")
            return self._get_fallback_weather(city, date)
    
    def _get_fallback_weather(self, city: str, date: Optional[date]) -> WeatherInfo:
        """
        Fallback weather information when API is unavailable
        """
        return WeatherInfo(
            date=date or dt_date.today(),
            temperature=20.0,
            condition="Weather data unavailable",
            humidity=60.0,
            wind_speed=10.0,
            description=f"Weather information for {city} is currently unavailable",
            data_source=DataSource.FALLBACK
        )
    
    async def get_weather_forecast(
        self,
        city: str,
        start_date: date,
        end_date: date
    ) -> List[WeatherInfo]:
        """
        Get weather forecast for a date range using OpenWeatherMap API
        """
        import aiohttp
        from datetime import datetime, timedelta
        try:
            if not self.openweather_key:
                print("[MapService] ERROR: OPENWEATHER_API_KEY is missing!")
                return []
            url = "http://api.openweathermap.org/data/2.5/forecast"
            params = {
                "q": city,
                "appid": self.openweather_key,
                "units": "metric"
            }
            timeout = aiohttp.ClientTimeout(total=30)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(url, params=params) as response:
                    print(f"[MapService] Forecast API status: {response.status}")
                    if response.status != 200:
                        print(f"[MapService] Forecast API error body: {await response.text()}")
                        return []
                    data = await response.json()
                    forecast_list = data.get("list", [])
                    if not forecast_list:
                        print(f"[MapService] No forecast data returned for {city}")
                        return []
                    # Process forecast data
                    forecast = []
                    from datetime import timedelta
                    current_date = start_date
                    while current_date <= end_date:
                        date_str = current_date.strftime("%Y-%m-%d")
                        # Find all forecasts for this date
                        day_items = [item for item in forecast_list if datetime.fromtimestamp(item["dt"]).strftime("%Y-%m-%d") == date_str]
                        if day_items:
                            # Pick the one closest to 12:00
                            target_hour = 12
                            day_forecast = min(day_items, key=lambda x: abs(datetime.fromtimestamp(x["dt"]).hour - target_hour))
                        else:
                            day_forecast = None
                        if day_forecast:
                            main = day_forecast.get("main", {})
                            weather = day_forecast.get("weather", [{}])[0]
                            wind = day_forecast.get("wind", {})
                            weather_info = WeatherInfo(
                                date=current_date,
                                temperature=main.get("temp", 20.0),
                                condition=weather.get("description", "Unknown"),
                                humidity=main.get("humidity", 60.0),
                                wind_speed=wind.get("speed", 10.0),
                                description=f"Weather in {city}: {weather.get('description', 'Unknown')}",
                                data_source=DataSource.REAL_API
                            )
                            forecast.append(weather_info)
                        current_date += timedelta(days=1)
                    print(f"[MapService] Returning {len(forecast)} days of forecast for {city}.")
                    return forecast
        except Exception as e:
            print(f"[MapService] ERROR fetching weather forecast: {e}")
            return []
    
    async def get_nearby_places(
        self,
        latitude: float,
        longitude: float,
        radius: int = 5000,
        place_type: Optional[str] = None
    ) -> List[Location]:
        """
        Get real nearby places using OpenTripMap API
        """
        try:
            if not self.opentripmap_key:
                return []
            
            url = "https://api.opentripmap.com/0.1/en/places/radius"
            params = {
                "lon": longitude,
                "lat": latitude,
                "radius": radius,
                "limit": 10,
                "apikey": self.opentripmap_key
            }
            
            # Add place type filter if specified
            if place_type:
                params["kinds"] = place_type
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status != 200:
                        return []
                    
                    data = await response.json()
                    features = data.get("features", [])
                    
                    if not features:
                        return []
                    
                    # Convert to Location objects
                    locations = []
                    for feature in features:
                        properties = feature.get("properties", {})
                        geometry = feature.get("geometry", {})
                        coordinates = geometry.get("coordinates", [])
                        
                        if len(coordinates) >= 2:
                            location = Location(
                                name=properties.get("name", "Unnamed Place"),
                                address=properties.get("address", {}).get("road", "Address not available"),
                                latitude=coordinates[1],
                                longitude=coordinates[0],
                                rating=properties.get("rating", 4.0),
                                description=properties.get("kinds", "place").replace("_", " ").title()
                            )
                            locations.append(location)
                    
                    return locations
                    
        except asyncio.TimeoutError:
            return []
        except Exception as e:
            print(f"Error fetching nearby places: {e}")
            return [] 