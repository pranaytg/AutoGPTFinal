import os
import requests
import aiohttp
import asyncio
from bs4 import BeautifulSoup
from typing import Dict, List, Optional
import json
from datetime import datetime, timedelta


def web_search(query: str) -> str:
    """Enhanced web search with better error handling"""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        params = {"q": query, "num": 5}
        r = requests.get("https://www.google.com/search", headers=headers, params=params, timeout=10)
        r.raise_for_status()
        
        soup = BeautifulSoup(r.text, "html.parser")
        links = soup.select(".tF2Cxc, .g")

        results = []
        for link in links[:5]:
            title_elem = link.select_one("h3")
            link_elem = link.select_one("a")
            snippet_elem = link.select_one(".VwiC3b")
            
            if title_elem and link_elem and "href" in link_elem.attrs:
                title = title_elem.text.strip()
                url = link_elem['href']
                snippet = snippet_elem.text.strip() if snippet_elem else ""
                results.append(f"**{title}**\n{snippet}\n{url}")

        if results:
            return "\n\n".join(results)
        else:
            return "No search results found for this query."
            
    except requests.RequestException as e:
        return f"Search failed due to network error: {str(e)}"
    except Exception as e:
        return f"Search failed: {str(e)}"


def budget_calc(details: str) -> str:
    """Enhanced budget calculator with better error handling"""
    try:
        # Clean the input and handle various formats
        expr = details.replace("=", "+").replace("x", "*").replace("×", "*")
        expr = expr.replace("₹", "").replace("$", "").replace(",", "")
        
        # Extract numbers and operators
        import re
        numbers = re.findall(r'\d+', expr)
        operators = re.findall(r'[+\-*/]', expr)
        
        if not numbers:
            return "No valid numbers found in budget calculation."
        
        # Calculate total
        total = sum(int(num) for num in numbers)
        
        # Format the result
        return f"Estimated total budget: ₹{total:,}"
        
    except Exception as e:
        return f"Budget calculation failed: {str(e)}"


async def search_flights_aerodb(route: str) -> str:
    """Enhanced flight search with real API integration"""
    try:
        # Parse route input
        parts = route.strip().split()
        if len(parts) < 3:
            return "Invalid route format. Expected: ORIGIN DEST DATE"
        
        origin, dest, date_str = parts[0], parts[1], parts[2]
        
        # Validate API key
        api_key = os.getenv("AERODATABOX_API_KEY")
        if not api_key:
            return "Flight search unavailable - API key not configured"
        
        headers = {
            "X-RapidAPI-Key": api_key,
            "X-RapidAPI-Host": "aerodatabox.p.rapidapi.com"
        }
        
        # Search for flights
        url = f"https://aerodatabox.p.rapidapi.com/flights/airports/icao/{origin}/{date_str}T00:00/{date_str}T23:59"
        params = {
            "direction": "Departure",
            "withLeg": "true",
            "withCancelled": "false",
            "withCodeshared": "true",
            "withCargo": "false",
            "withPrivate": "false"
        }

        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers, params=params, timeout=30) as response:
                if response.status != 200:
                    return f"Flight search failed - API returned status {response.status}"
                
                data = await response.json()
                flights_data = data.get("departures", [])

                if not flights_data:
                    return f"No flights found for route {origin} to {dest} on {date_str}"

                # Filter flights to destination
                matching_flights = [
                    f for f in flights_data 
                    if f.get('arrival', {}).get('airport', {}).get('icao') == dest
                ]

                if not matching_flights:
                    return f"No direct flights found from {origin} to {dest} on {date_str}"

                # Format flight results
                results = []
                for flight in matching_flights[:5]:  # Limit to 5 results
                    departure = flight.get('departure', {})
                    arrival = flight.get('arrival', {})
                    airline = flight.get('airline', {})
                    
                    flight_info = (
                        f"✈️ {airline.get('name', 'Unknown')} {flight.get('number', 'N/A')}\n"
                        f"🛫 {departure.get('scheduledTimeLocal', 'N/A')} → "
                        f"🛬 {arrival.get('scheduledTimeLocal', 'N/A')}\n"
                        f"📍 {origin} → {dest}"
                    )
                    results.append(flight_info)

                return "\n\n".join(results) if results else "No flights found for that route/date."

    except asyncio.TimeoutError:
        return "Flight search timed out. Please try again."
    except Exception as e:
        return f"Flight search failed: {str(e)}"


async def search_hotels_tripmap(city: str) -> str:
    """Enhanced hotel search with real OpenTripMap API"""
    try:
        api_key = os.getenv("OPENTRIPMAP_API_KEY")
        if not api_key:
            return "Hotel search unavailable - API key not configured"
        
        # First, get city coordinates
        geo_url = "https://api.opentripmap.com/0.1/en/places/geoname"
        geo_params = {"name": city, "apikey": api_key}
        
        async with aiohttp.ClientSession() as session:
            async with session.get(geo_url, params=geo_params, timeout=30) as response:
                if response.status != 200:
                    return f"City lookup failed for {city}"
                
                geo_data = await response.json()
                lon, lat = geo_data.get("lon"), geo_data.get("lat")
                
                if not lon or not lat:
                    return f"City '{city}' not found. Please check the spelling."

                # Search for hotels
                hotels_url = "https://api.opentripmap.com/0.1/en/places/radius"
                hotels_params = {
                    "lon": lon,
                    "lat": lat,
                    "radius": 5000,
                    "kinds": "hotels,accomodations",
                    "limit": 10,
                    "apikey": api_key
                }
                
                async with session.get(hotels_url, params=hotels_params, timeout=30) as response:
                    if response.status != 200:
                        return f"Hotel search failed for {city}"
                    
                    hotels_data = await response.json()
                    places = hotels_data.get("features", [])

                    if not places:
                        return f"No hotels found in {city}"

                    # Format hotel results
                    results = []
                    for place in places[:8]:  # Limit to 8 results
                        properties = place.get("properties", {})
                        name = properties.get("name", "Unnamed Hotel")
                        address = properties.get("address", {}).get("road", "Address not available")
                        rating = properties.get("rating", "N/A")
                        
                        hotel_info = f"🏨 {name}\n📍 {address}\n⭐ Rating: {rating}"
                        results.append(hotel_info)

                    return "\n\n".join(results) if results else f"No hotels found in {city}"

    except asyncio.TimeoutError:
        return "Hotel search timed out. Please try again."
    except Exception as e:
        return f"Hotel search failed: {str(e)}"


async def get_weather_info(city: str) -> str:
    """Get real weather information using OpenWeatherMap API"""
    try:
        api_key = os.getenv("OPENWEATHER_API_KEY")
        if not api_key:
            return "Weather information unavailable - API key not configured"
        
        url = "http://api.openweathermap.org/data/2.5/weather"
        params = {
            "q": city,
            "appid": api_key,
            "units": "metric"
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params, timeout=30) as response:
                if response.status != 200:
                    return f"Weather data unavailable for {city}"
                
                data = await response.json()
                
                temp = data.get("main", {}).get("temp", "N/A")
                humidity = data.get("main", {}).get("humidity", "N/A")
                description = data.get("weather", [{}])[0].get("description", "Unknown")
                wind_speed = data.get("wind", {}).get("speed", "N/A")
                
                weather_info = (
                    f"🌤️ Weather in {city}:\n"
                    f"🌡️ Temperature: {temp}°C\n"
                    f"💧 Humidity: {humidity}%\n"
                    f"🌪️ Wind: {wind_speed} m/s\n"
                    f"☁️ Conditions: {description.title()}"
                )
                
                return weather_info

    except asyncio.TimeoutError:
        return "Weather information temporarily unavailable"
    except Exception as e:
        return f"Weather lookup failed: {str(e)}"


# Simple PDF generation
from reportlab.pdfgen import canvas
def generate_pdf(results):
    os.makedirs("output", exist_ok=True)
    path = "output/travel_plan.pdf"
    c = canvas.Canvas(path)
    c.setFont("Helvetica", 14)
    c.drawString(100, 800, "AutoGPT Travel Plan")
    y = 760
    for r in results:
        for line in r["summary"].split("\n"):
            c.drawString(60, y, f"- {line[:90]}")
            y -= 20
            if y < 60:
                c.showPage()
                y = 800
    c.save()
    return path
