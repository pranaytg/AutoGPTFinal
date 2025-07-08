# AutoGPT-for-You Setup Guide

## 🚀 Quick Start

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   cd frontend && npm install
   ```

2. **Configure Environment Variables**
   Create a `.env` file in the root directory with the following variables:

   ```env
   # OpenAI API Key (Required for GPT-4o)
   OPENAI_API_KEY=your_openai_api_key_here

   # Flight Search API (Optional - for real flight data)
   AERODATABOX_API_KEY=your_aerodatabox_api_key_here

   # Hotel Search API (Optional - for real hotel data)
   OPENTRIPMAP_API_KEY=your_opentripmap_api_key_here

   # Weather API (Optional - for real weather data)
   OPENWEATHER_API_KEY=your_openweather_api_key_here

   # Google Maps API (Optional - for route planning)
   GOOGLE_MAPS_API_KEY=your_google_maps_api_key_here
   ```

3. **Get API Keys**

   ### Required:
   - **OpenAI API Key**: Get from [OpenAI Platform](https://platform.openai.com/api-keys)
   
   ### Optional (for real data):
   - **AeroDataBox API**: Get from [RapidAPI](https://rapidapi.com/aerodatabox-aerodatabox-default/api/flight-data-provider/)
   - **OpenTripMap API**: Get from [OpenTripMap](https://opentripmap.io/developers)
   - **OpenWeatherMap API**: Get from [OpenWeatherMap](https://openweathermap.org/api)
   - **Google Maps API**: Get from [Google Cloud Console](https://console.cloud.google.com/)

4. **Run the Application**
   ```bash
   # Start the backend
   python backend/main.py
   
   # Start the frontend (in another terminal)
   cd frontend && npm run dev
   
   # Or run the Streamlit app
   streamlit run main.py
   ```

## 🔧 Optimizations Made

### GPT-4o Integration
- Upgraded from GPT-4o-mini to GPT-4o for better reasoning
- Optimized prompts for improved performance
- Enhanced error handling and response parsing

### Real API Integration
- **Flight Search**: Real flight data via AeroDataBox API
- **Hotel Search**: Real hotel data via OpenTripMap API
- **Weather Data**: Real weather information via OpenWeatherMap API
- **Route Planning**: Google Maps API integration for accurate routing

### Map Functionality
- Fixed React Leaflet integration
- Added proper error handling for missing data
- Improved map rendering and performance
- Added fallback states when no location data is available

### Error Handling
- Graceful degradation when APIs are unavailable
- "No data found" responses instead of demo data
- Better user feedback and error messages
- Retry mechanisms for failed API calls

## 🌟 Features

- **AI-Powered Planning**: GPT-4o generates intelligent travel plans
- **Real-Time Data**: Live flight, hotel, and weather information
- **Interactive Maps**: Visual trip planning with location markers
- **Budget Tracking**: Automatic cost calculation and breakdown
- **PDF Reports**: Downloadable travel plans
- **Responsive UI**: Modern, mobile-friendly interface

## 🐛 Troubleshooting

### Common Issues:

1. **"API key not configured" errors**
   - Ensure all required API keys are set in `.env`
   - Check that the `.env` file is in the root directory

2. **Map not loading**
   - Check browser console for errors
   - Ensure internet connection for map tiles
   - Verify React Leaflet dependencies are installed

3. **Async function errors**
   - Ensure you're using Python 3.7+ for async support
   - Check that aiohttp is properly installed

4. **Frontend build errors**
   - Clear node_modules and reinstall: `rm -rf node_modules && npm install`
   - Check TypeScript version compatibility

## 📝 API Usage Notes

- **OpenAI**: Uses GPT-4o for planning and summarization
- **AeroDataBox**: Free tier available, rate limits apply
- **OpenTripMap**: Free tier with generous limits
- **OpenWeatherMap**: Free tier available
- **Google Maps**: Requires billing setup, but has free tier

## 🔄 Updates

This version includes:
- ✅ GPT-4o optimization
- ✅ Real API integration
- ✅ Fixed map functionality
- ✅ Removed demo data
- ✅ Enhanced error handling
- ✅ Better user experience 