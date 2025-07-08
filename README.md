# 🚀 AutoGPT-for-You - AI Travel Companion

A powerful AI-powered trip planning application optimized for GPT-4o that creates personalized travel itineraries with real-time data, interactive maps, and comprehensive budget tracking.

## ✨ Features

### 🧠 GPT-4o Powered Planning
- **Advanced AI Reasoning**: Uses GPT-4o for superior planning and analysis
- **Smart Itinerary Generation**: AI creates personalized day-by-day plans based on your preferences
- **Intelligent Recommendations**: Get destination-specific tips and hidden gems
- **Natural Language Input**: Simply say "Plan a 5-day trip to Japan for ₹50k"

### 🎯 Complete Travel Planning
- **Real Flight Search**: Live flight data via AeroDataBox API
- **Real Hotel Data**: Actual hotel information via OpenTripMap API
- **Real Weather Data**: Live weather forecasts via OpenWeatherMap API
- **Activity Planning**: Sightseeing, food, adventure, and cultural activities
- **Budget Management**: Detailed cost breakdown and savings tips
- **Route Planning**: Google Maps integration for accurate directions

### 🗺️ Interactive Experience
- **Fixed Interactive Maps**: Visualize your trip with hotel and activity locations
- **Real-time Data**: Live pricing and availability updates
- **Responsive Design**: Beautiful UI that works on all devices
- **No Demo Data**: Real information or "no data found" responses

### 💰 Budget Intelligence
- **Smart Budget Allocation**: AI optimizes spending across categories
- **Cost Tracking**: Real-time budget monitoring
- **Savings Tips**: Personalized recommendations to save money
- **Currency Support**: INR (Indian Rupees) with easy conversion

## 🔧 Recent Optimizations

### GPT-4o Integration
- ✅ Upgraded from GPT-4o-mini to GPT-4o for better reasoning
- ✅ Optimized prompts for improved performance
- ✅ Enhanced error handling and response parsing
- ✅ Better task planning and execution

### Real API Integration
- ✅ **Flight Search**: Real flight data via AeroDataBox API
- ✅ **Hotel Search**: Real hotel data via OpenTripMap API
- ✅ **Weather Data**: Real weather information via OpenWeatherMap API
- ✅ **Route Planning**: Google Maps API integration for accurate routing

### Map Functionality
- ✅ Fixed React Leaflet integration
- ✅ Added proper error handling for missing data
- ✅ Improved map rendering and performance
- ✅ Added fallback states when no location data is available

### Error Handling
- ✅ Graceful degradation when APIs are unavailable
- ✅ "No data found" responses instead of demo data
- ✅ Better user feedback and error messages
- ✅ Retry mechanisms for failed API calls

## 🏗️ Architecture

### Backend (FastAPI + Python)
```
backend/
├── main.py                 # FastAPI application entry point
├── models/
│   └── trip_models.py      # Pydantic models for data validation
├── services/
│   ├── trip_planner.py     # AI-powered trip planning logic
│   ├── flight_service.py   # Flight search and booking
│   ├── hotel_service.py    # Hotel search and availability
│   ├── budget_service.py   # Budget calculation and optimization
│   └── map_service.py      # Maps, attractions, and weather (Real APIs)
```

### Frontend (Next.js + TypeScript)
```
frontend/
├── app/
│   ├── page.tsx           # Main landing page
│   └── layout.tsx         # Root layout with metadata
├── components/
│   ├── TripPlannerForm.tsx # Interactive trip planning form
│   ├── TripResults.tsx     # Comprehensive trip display
│   ├── TripMap.tsx         # Interactive map component (Fixed)
│   ├── BudgetChart.tsx     # Budget visualization
│   └── DayPlanCard.tsx     # Daily itinerary cards
├── types/
│   └── trip.ts            # TypeScript type definitions
└── lib/
    └── api.ts             # API client for backend communication
```

### Agent System (Streamlit)
```
agent/
├── planner_chain.py       # GPT-4o powered task planning
├── tasks.py              # Task execution with async support
├── tools.py              # Real API integrations
├── summarizer_chain.py   # GPT-4o powered summarization
└── pdf_gen.py           # PDF report generation
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 18+
- OpenAI API Key (Required)
- Additional API keys for enhanced features (Optional)

### Backend Setup

1. **Clone and navigate to the project**
   ```bash
   cd AutoGPT
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   Create a `.env` file in the root directory:
   ```env
   # Required
   OPENAI_API_KEY=your_openai_api_key_here
   
   # Optional (for real data)
   AERODATABOX_API_KEY=your_aerodatabox_api_key_here
   OPENTRIPMAP_API_KEY=your_opentripmap_api_key_here
   OPENWEATHER_API_KEY=your_openweather_api_key_here
   GOOGLE_MAPS_API_KEY=your_google_maps_api_key_here
   ```

4. **Start the backend server**
   ```bash
   cd backend
   python main.py
   ```
   
   The API will be available at `http://localhost:8000`

### Frontend Setup

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Start the development server**
   ```bash
   npm run dev
   ```
   
   The app will be available at `http://localhost:3000`

### Streamlit App (Alternative)

For a simpler interface, run the Streamlit app:
```bash
streamlit run main.py
```

## 🎯 Usage Examples

### Basic Trip Planning
```
"Plan a 5-day trip to Japan for ₹50k"
```

### Specific Requirements
```
"Plan a luxury 7-day vacation in Singapore for ₹1L with focus on food and shopping"
```

### Adventure Trip
```
"Plan an adventure trip to Thailand for ₹35k with outdoor activities"
```

## 🔧 Configuration

### API Keys Setup

1. **OpenAI API Key** (Required)
   - Get from [OpenAI Platform](https://platform.openai.com/)
   - Used for GPT-4o powered itinerary generation

2. **AeroDataBox API Key** (Optional)
   - Get from [RapidAPI](https://rapidapi.com/aerodatabox-aerodatabox-default/api/flight-data/)
   - Used for real flight data

3. **OpenTripMap API Key** (Optional)
   - Get from [OpenTripMap](https://opentripmap.io/)
   - Used for attractions and hotel data

4. **OpenWeather API Key** (Optional)
   - Get from [OpenWeather](https://openweathermap.org/api)
   - Used for weather forecasts

5. **Google Maps API Key** (Optional)
   - Get from [Google Cloud Console](https://console.cloud.google.com/)
   - Used for route planning and directions

### Environment Variables

Create a `.env` file in the root directory:

```env
# Required
OPENAI_API_KEY=sk-your-openai-api-key

# Optional (for enhanced features)
AERODATABOX_API_KEY=your-aerodatabox-key
OPENTRIPMAP_API_KEY=your-opentripmap-key
OPENWEATHER_API_KEY=your-openweather-key
GOOGLE_MAPS_API_KEY=your-google-maps-key
```

## 🎨 Customization

### Styling
- The frontend uses Tailwind CSS for styling
- Customize colors and themes in `frontend/app/globals.css`
- Modify component styles in individual component files

### AI Prompts
- Customize AI behavior in `agent/planner_chain.py`
- Modify the LangChain prompts for different planning styles
- Add new travel preferences and activity types

### Budget Templates
- Add new destinations in `backend/services/budget_service.py`
- Customize budget categories and cost estimates
- Modify currency and pricing logic

## 🚀 Deployment

### Backend Deployment
1. **Docker** (Recommended)
   ```bash
   docker build -t autogpt-backend .
   docker run -p 8000:8000 autogpt-backend
   ```

2. **Direct Deployment**
   ```bash
   cd backend
   python main.py
   ```

### Frontend Deployment
1. **Vercel** (Recommended)
   ```bash
   cd frontend
   npm run build
   vercel --prod
   ```

2. **Netlify**
   ```bash
   cd frontend
   npm run build
   netlify deploy --prod
   ```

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

## 🔄 Recent Updates

This version includes:
- ✅ GPT-4o optimization for better reasoning
- ✅ Real API integration (no more demo data)
- ✅ Fixed map functionality with proper error handling
- ✅ Enhanced async support for better performance
- ✅ Improved error handling and user feedback
- ✅ Better progress tracking and status updates
