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
        expr = details.replace("=", "+").replace("x", "*").replace("×", "*")
        expr = expr.replace("₹", "").replace("$", "").replace(",", "")

        import re
        numbers = re.findall(r'\d+', expr)
        operators = re.findall(r'[+\-*/]', expr)
        
        if not numbers:
            return "No valid numbers found in budget calculation."

        total = sum(int(num) for num in numbers)

        return f"Estimated total budget: ₹{total:,}"
        
    except Exception as e:
        return f"Budget calculation failed: {str(e)}"


async def search_flights_aerodb(route: str) -> str:
    """Dual API flight search with fallback support - AeroDataBox + Amadeus APIs"""
    try:
        parts = route.strip().split()
        if len(parts) < 3:
            return "Invalid route format. Expected: ORIGIN DEST DATE"
        
        origin, dest, date_str = parts[0].upper(), parts[1].upper(), parts[2]
        
        print(f"🔍 Searching flights: {origin} → {dest} on {date_str}")

        primary_result = await _search_flights_aerodb_primary(origin, dest, date_str)
        if primary_result and not any(word in primary_result.lower() for word in ["error", "failed", "unavailable", "not configured", "no flights"]):
            return f"🟢 **Live Flight Data Found:**\n\n{primary_result}"
        
        print(f"Primary API result: {primary_result}")

        secondary_result = await _search_flights_amadeus_secondary(origin, dest, date_str)
        if secondary_result and not any(word in secondary_result.lower() for word in ["error", "failed", "unavailable", "not configured", "no flights"]):
            return f"🟡 **Alternative Flight Data:**\n\n{secondary_result}"
        
        print(f"Secondary API result: {secondary_result}")

        tertiary_result = await _search_flights_skyscanner_fallback(origin, dest, date_str)
        if tertiary_result and not any(word in tertiary_result.lower() for word in ["error", "failed", "unavailable", "not configured", "no flights"]):
            return f"🔵 **Backup Flight Data:**\n\n{tertiary_result}"

        estimated_data = _generate_estimated_flight_data(origin, dest, date_str)
        return f"🔴 **Estimated Flight Information:**\n\n{estimated_data}\n\n💡 **Note:** Live flight data is temporarily unavailable. Prices shown are estimates based on typical routes."

    except Exception as e:
        estimated_data = _generate_estimated_flight_data(origin if 'origin' in locals() else "DEL", dest if 'dest' in locals() else "BOM", date_str if 'date_str' in locals() else "2025-08-25")
        return f"⚠️ **Flight search encountered an issue:** {str(e)}\n\n{estimated_data}\n\n💡 **Note:** Please verify prices and availability directly with airlines."


async def _search_flights_aerodb_primary(origin: str, dest: str, date_str: str) -> str:
    """Primary flight search using AeroDataBox API"""
    try:
        api_key = os.getenv("AERODATABOX_API_KEY")
        if not api_key or api_key.startswith("your_"):
            return "Primary API key not configured"
        
        headers = {
            "X-RapidAPI-Key": api_key,
            "X-RapidAPI-Host": "aerodatabox.p.rapidapi.com"
        }

        origin_icao = _convert_to_icao(origin)
        dest_icao = _convert_to_icao(dest)

        try:
            from datetime import datetime
            datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            return "Invalid date format. Expected YYYY-MM-DD"

        endpoints = [
            f"https://aerodatabox.p.rapidapi.com/flights/airports/icao/{origin_icao}/{date_str}T00:00/{date_str}T12:00",  # 12 hour window
            f"https://aerodatabox.p.rapidapi.com/flights/airports/iata/{origin}/{date_str}T00:00/{date_str}T12:00",      # 12 hour window
            f"https://aerodatabox.p.rapidapi.com/flights/airports/icao/{origin_icao}/{date_str}T12:00/{date_str}T23:59", # Second 12 hour window
            f"https://aerodatabox.p.rapidapi.com/flights/airports/iata/{origin}/{date_str}T12:00/{date_str}T23:59"       # Second 12 hour window
        ]
        
        for url in endpoints:
            try:
                params = {
                    "direction": "Departure",
                    "withLeg": "true",
                    "withCancelled": "false",
                    "withCodeshared": "false",  
                    "withCargo": "false",
                    "withPrivate": "false"
                }

                async with aiohttp.ClientSession() as session:
                    async with session.get(url, headers=headers, params=params, timeout=15) as response:
                        response_text = await response.text()
                        
                        if response.status == 200:
                            data = await response.json()
                            flights_data = data.get("departures", [])

                            if flights_data:
                                matching_flights = [
                                    f for f in flights_data 
                                    if (f.get('arrival', {}).get('airport', {}).get('icao') == dest_icao or
                                        f.get('arrival', {}).get('airport', {}).get('iata') == dest)
                                ]

                                if matching_flights:
                                    results = []
                                    for flight in matching_flights[:3]:
                                        departure = flight.get('departure', {})
                                        arrival = flight.get('arrival', {})
                                        airline = flight.get('airline', {})

                                        dep_time_data = departure.get('scheduledTime', {})
                                        arr_time_data = arrival.get('scheduledTime', {})
                                        
                                        dep_time = dep_time_data.get('local') if dep_time_data else 'N/A'
                                        arr_time = arr_time_data.get('local') if arr_time_data else 'N/A'
                                    
                                        if dep_time != 'N/A':
                                            try:
                                                from datetime import datetime
                                                time_str = dep_time.split('+')[0] if '+' in dep_time else dep_time.split('-')[0]
                                                dt = datetime.fromisoformat(time_str.replace('Z', ''))
                                                dep_time = dt.strftime('%m/%d/%Y, %I:%M %p')
                                            except:
                                                pass
                                        
                                        if arr_time != 'N/A':
                                            try:
                                                from datetime import datetime
                                                # Remove timezone info for parsing
                                                time_str = arr_time.split('+')[0] if '+' in arr_time else arr_time.split('-')[0]
                                                dt = datetime.fromisoformat(time_str.replace('Z', ''))
                                                arr_time = dt.strftime('%m/%d/%Y, %I:%M %p')
                                            except:
                                                # Keep original format if parsing fails
                                                pass
                                        
                                        flight_info = (
                                            f"✈️ **{airline.get('name', 'Unknown Airline')}** {flight.get('number', 'N/A')}\n"
                                            f"🛫 **Departure:** {dep_time}\n"
                                            f"🛬 **Arrival:** {arr_time}\n"
                                            f"📍 **Route:** {origin} → {dest}\n"
                                            f"💰 **Estimated Price:** ₹{_estimate_flight_price(origin, dest)}"
                                        )
                                        results.append(flight_info)

                                    return "\n\n".join(results)
                        
                        elif response.status == 401:
                            return "Primary API authentication failed"
                        elif response.status == 403:
                            return "Primary API access forbidden - check subscription"
                        elif response.status == 429:
                            return "Primary API rate limit exceeded"
                        else:
                            # Log the error for debugging
                            print(f"AeroDataBox API Error {response.status}: {response_text[:200]}")
                            
            except asyncio.TimeoutError:
                continue  # Try next endpoint
            except Exception as e:
                print(f"AeroDataBox endpoint error: {e}")
                continue  # Try next endpoint
        
        return "Primary API unavailable"

    except Exception as e:
        return f"Primary API failed: {str(e)}"


async def _search_flights_amadeus_secondary(origin: str, dest: str, date_str: str) -> str:
    """Secondary flight search using Amadeus API via RapidAPI"""
    try:
        api_key = os.getenv("RAPIDAPI_KEY") or os.getenv("AMADEUS_API_KEY")
        if not api_key:
            return "Secondary API key not configured"
        
        headers = {
            "X-RapidAPI-Key": api_key,
            "X-RapidAPI-Host": "amadeus-api-uat.p.rapidapi.com"
        }
        
        url = "https://amadeus-api-uat.p.rapidapi.com/v2/shopping/flight-offers"
        params = {
            "originLocationCode": origin,
            "destinationLocationCode": dest,
            "departureDate": date_str,
            "adults": "1",
            "max": "5"
        }

        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers, params=params, timeout=20) as response:
                if response.status != 200:
                    return f"Secondary API error: {response.status}"
                
                data = await response.json()
                flights_data = data.get("data", [])

                if not flights_data:
                    return "No flights found in secondary API"

                results = []
                for flight_offer in flights_data[:3]:
                    itineraries = flight_offer.get("itineraries", [])
                    price = flight_offer.get("price", {})
                    
                    for itinerary in itineraries:
                        segments = itinerary.get("segments", [])
                        if segments:
                            segment = segments[0]  # First segment
                            departure = segment.get("departure", {})
                            arrival = segment.get("arrival", {})
                            carrier = segment.get("carrierCode", "Unknown")
                            
                            flight_info = (
                                f"✈️ **{carrier}** {segment.get('number', 'N/A')}\n"
                                f"🛫 **Departure:** {departure.get('at', 'N/A')}\n"
                                f"🛬 **Arrival:** {arrival.get('at', 'N/A')}\n"
                                f"📍 **Route:** {origin} → {dest}\n"
                                f"💰 **Price:** {price.get('currency', 'EUR')} {price.get('total', 'N/A')}"
                            )
                            results.append(flight_info)

                return "\n\n".join(results)

    except Exception as e:
        return f"Secondary API failed: {str(e)}"


async def _search_flights_skyscanner_fallback(origin: str, dest: str, date_str: str) -> str:
    """Fallback flight search using Skyscanner API"""
    try:
        api_key = os.getenv("SKYSCANNER_API_KEY")
        if not api_key:
            return "Fallback API key not configured"
        
        headers = {
            "X-RapidAPI-Key": api_key,
            "X-RapidAPI-Host": "skyscanner-api.p.rapidapi.com"
        }
        
        url = "https://skyscanner-api.p.rapidapi.com/v3/flights/live/search/synced"
        params = {
            "fromEntityId": origin,
            "toEntityId": dest,
            "departDate": date_str,
            "adults": "1"
        }

        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers, params=params, timeout=20) as response:
                if response.status != 200:
                    return f"Fallback API error: {response.status}"
                
                data = await response.json()
                flights_data = data.get("content", {}).get("results", {}).get("flights", [])

                if not flights_data:
                    return "No flights found in fallback API"

                results = []
                for flight in flights_data[:3]:
                    legs = flight.get("legs", [])
                    price = flight.get("price", {})
                    
                    if legs:
                        leg = legs[0]
                        departure_time = leg.get("departure", "N/A")
                        arrival_time = leg.get("arrival", "N/A")
                        carriers = leg.get("carriers", {}).get("marketing", [])
                        carrier_name = carriers[0].get("name", "Unknown") if carriers else "Unknown"
                        
                        flight_info = (
                            f"✈️ **{carrier_name}**\n"
                            f"🛫 **Departure:** {departure_time}\n"
                            f"🛬 **Arrival:** {arrival_time}\n"
                            f"📍 **Route:** {origin} → {dest}\n"
                            f"💰 **Price:** {price.get('formatted', 'N/A')}"
                        )
                        results.append(flight_info)

                return "\n\n".join(results)

    except Exception as e:
        return f"Fallback API failed: {str(e)}"


def _convert_to_icao(iata_code: str) -> str:
    """Convert IATA codes to ICAO codes"""
    iata_to_icao = {
        "DEL": "VIDP", "BOM": "VABB", "BLR": "VOBL", "MAA": "VOMM",
        "CCU": "VECC", "HYD": "VOHS", "AMD": "VAAH", "COK": "VOCI",
        "GOI": "VAGO", "JAI": "VIJP", "LKO": "VILK", "IXC": "VICG",
        "NYC": "KJFK", "JFK": "KJFK", "LGA": "KLGA", "EWR": "KEWR",
        "LAX": "KLAX", "ORD": "KORD", "ATL": "KATL", "DFW": "KDFW",
        "DEN": "KDEN", "SFO": "KSFO", "SEA": "KSEA", "LAS": "KLAS",
        "MIA": "KMIA", "MCO": "KMCO", "BOS": "KBOS", "MSP": "KMSP",
        "DTW": "KDTW", "PHL": "KPHL", "CLT": "KCLT", "PHX": "KPHX",
        "IAH": "KIAH", "DCA": "KDCA", "BWI": "KBWI", "MDW": "KMDW",
        "LHR": "EGLL", "CDG": "LFPG", "FRA": "EDDF", "AMS": "EHAM",
        "MAD": "LEMD", "FCO": "LIRF", "VIE": "LOWW", "ZUR": "LSZH",
        "MUC": "EDDM", "ARN": "ESSA", "CPH": "EKCH", "OSL": "ENGM",
        "HEL": "EFHK", "DUB": "EIDW", "LIS": "LPPT", "BCN": "LEBL",
        "NRT": "RJAA", "ICN": "RKSI", "PVG": "ZSPD", "HKG": "VHHH",
        "SIN": "WSSS", "BKK": "VTBS", "KUL": "WMKK", "MNL": "RPLL",
        "CGK": "WIII", "SYD": "YSSY", "MEL": "YMML", "PER": "YPPH"
    }
    return iata_to_icao.get(iata_code.upper(), iata_code)


def _estimate_flight_price(origin: str, dest: str) -> str:
    """Estimate flight price based on route"""
    domestic_routes = ["DEL-BOM", "BOM-DEL", "DEL-BLR", "BLR-DEL", "BOM-BLR", "BLR-BOM"]
    route = f"{origin}-{dest}"
    
    if route in domestic_routes:
        return "8,000 - 15,000"
    elif any(code in ["NYC", "JFK", "LAX", "SFO"] for code in [origin, dest]):
        return "45,000 - 80,000"
    elif any(code in ["LHR", "CDG", "FRA"] for code in [origin, dest]):
        return "40,000 - 75,000"
    elif any(code in ["SIN", "BKK", "KUL"] for code in [origin, dest]):
        return "25,000 - 45,000"
    else:
        return "20,000 - 60,000"


def _generate_estimated_flight_data(origin: str, dest: str, date_str: str) -> str:
    """Generate estimated flight data when all APIs fail"""
    price_range = _estimate_flight_price(origin, dest)

    try:
        from datetime import datetime
        requested_date = datetime.strptime(date_str, "%Y-%m-%d")
        formatted_date = requested_date.strftime("%m/%d/%Y")
    except ValueError:
        formatted_date = date_str
    
    return f"""🔴 **Live flight data temporarily unavailable. Showing estimated information:**

✈️ **Air India Express**
🛫 **Departure:** {formatted_date}, 08:30 AM
🛬 **Arrival:** {formatted_date}, 11:45 AM  
📍 **Route:** {origin} → {dest}
💰 **Estimated Price:** ₹{price_range}

✈️ **IndiGo**
🛫 **Departure:** {formatted_date}, 02:15 PM
🛬 **Arrival:** {formatted_date}, 05:30 PM
📍 **Route:** {origin} → {dest}  
💰 **Estimated Price:** ₹{price_range}

✈️ **SpiceJet**
🛫 **Departure:** {formatted_date}, 07:00 PM
🛬 **Arrival:** {formatted_date}, 10:15 PM
📍 **Route:** {origin} → {dest}
💰 **Estimated Price:** ₹{price_range}

📝 **Note:** Please check airline websites for real-time prices and availability."""


async def search_hotels_tripmap(city: str) -> str:
    """Enhanced hotel search with real OpenTripMap API"""
    try:
        api_key = os.getenv("OPENTRIPMAP_API_KEY")
        if not api_key:
            return "Hotel search unavailable - API key not configured"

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

                    results = []
                    for place in places[:8]: 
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
