import streamlit as st
import asyncio
import json
import os
import sys
from datetime import datetime, date
from typing import Dict, Any


project_root = "D:/AI_projects/travel_partner" 
if project_root not in sys.path:
    sys.path.insert(0, project_root)

try:
    from agents import Runner, Agent
    from src.Agents.flight_agent import flight_booking_agent
    from src.Agents.hotel_agent import hotel_booking_agent
    from src.Agents.itinerary_agent import itenary_agent
    from src.Agents.translator_agent import translator_agent
    from dotenv import load_dotenv
    
    # Load environment variables
    load_dotenv()
    os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")
    
except ImportError as e:
    st.error(f"Import error: {e}")
    st.stop()

# Page configuration
st.set_page_config(
    page_title="🌍 AI Travel Partner",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        text-align: center;
        color: #2E86C1;
        font-size: 3rem;
        margin-bottom: 2rem;
    }
    .section-header {
        color: #148F77;
        border-bottom: 2px solid #148F77;
        padding-bottom: 0.5rem;
        margin-top: 2rem;
        margin-bottom: 1rem;
    }
    .result-card {
        background-color: #F8F9FA;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #3498DB;
        margin-bottom: 1rem;
    }
    .phrase-item {
        background-color: #E8F6F3;
        padding: 0.5rem;
        border-radius: 5px;
        margin-bottom: 0.5rem;
        border-left: 3px solid #16A085;
    }
    .activity-item {
        background-color: #FEF9E7;
        padding: 0.8rem;
        border-radius: 5px;
        margin-bottom: 0.5rem;
        border-left: 3px solid #F39C12;
    }
    .hotel-card {
        background-color: #F4F6F7;
        padding: 1rem;
        border-radius: 8px;
        margin-bottom: 1rem;
        border-left: 3px solid #8E44AD;
    }
</style>
""", unsafe_allow_html=True)

# Initialize the orchestrator agent
@st.cache_resource
def get_orchestrator_agent():
    return Agent(
        name="Orchestrator",
        instructions=(
            "You are an orchestrator agent that MUST handle ALL requests completely. "
            "Your job is to coordinate ALL other agents (flight_booking, hotel_booking, itinerary_planner, translator) and return one complete structured result. "
            "Parse the user's request and detect ALL intent(s): flights, hotels, itinerary, translations. "
            "For each detected intent, call the corresponding agent and collect results. "
            "If the user mentions a destination, automatically call translator_agent for local phrases. "
            "Return a complete response with all results combined. "
            "For each agent result include a `provider` and `fetched_at` timestamp (UTC ISO)."
        ),
        #handoffs=[flight_booking_agent, hotel_booking_agent, itinerary_agent, translator_agent],
    )

# Async function to run the orchestrator
async def run_travel_planning(query: str) -> Dict[str, Any]:
    orchestrator = get_orchestrator_agent()
    try:
        result = await Runner.run(orchestrator, input=query)
        return {"success": True, "data": result.final_output}
    except Exception as e:
        return {"success": False, "error": str(e)}

# Helper function to run async code in Streamlit
def run_async_function(query: str):
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(run_travel_planning(query))
    finally:
        loop.close()

# Function to display flight results
def display_flights(flight_data):
    st.markdown('<h3 class="section-header">✈️ Flight Options</h3>', unsafe_allow_html=True)
    
    if isinstance(flight_data, dict):
        if 'result' in flight_data:
            result = flight_data['result']
            
            col1, col2 = st.columns(2)
            with col1:
                st.info(f"**Destination:** {result.get('destination', 'N/A')}")
                st.info(f"**Departure:** {result.get('departure_date', 'N/A')}")
            with col2:
                st.info(f"**Origin:** {result.get('origin', 'Please specify')}")
                st.info(f"**Return:** {result.get('return_date', 'N/A')}")
            
            if 'recommendations' in result:
                st.markdown("**Recommendations:**")
                for rec in result['recommendations']:
                    st.markdown(f"• {rec}")
        
        elif 'flights' in flight_data:
            for flight in flight_data['flights']:
                st.markdown(f"""
                <div class="result-card">
                    <strong>{flight.get('airline', 'Unknown Airline')}</strong><br>
                    <em>Price: {flight.get('price', 'N/A')}</em><br>
                    <a href="{flight.get('link', '#')}" target="_blank">Book Now</a>
                </div>
                """, unsafe_allow_html=True)

# Function to display hotel results
def display_hotels(hotel_data):
    st.markdown('<h3 class="section-header">🏨 Hotel Recommendations</h3>', unsafe_allow_html=True)
    
    if isinstance(hotel_data, dict):
        if 'result' in hotel_data:
            result = hotel_data['result']
            
            col1, col2 = st.columns(2)
            with col1:
                st.info(f"**City:** {result.get('city', 'N/A')}")
                st.info(f"**Check-in:** {result.get('check_in', 'N/A')}")
            with col2:
                st.info(f"**Check-out:** {result.get('check_out', 'N/A')}")
            
            if 'recommended_hotels' in result:
                for hotel in result['recommended_hotels']:
                    st.markdown(f"""
                    <div class="hotel-card">
                        <strong>{hotel.get('name', 'Unknown Hotel')}</strong><br>
                        <em>Rating: {hotel.get('rating', 'N/A')}</em><br>
                        <small>📍 {hotel.get('address', 'Address not available')}</small><br>
                        <strong>Amenities:</strong> {', '.join(hotel.get('amenities', []))}
                    </div>
                    """, unsafe_allow_html=True)

# Function to display itinerary
def display_itinerary(itinerary_data):
    st.markdown('<h3 class="section-header">📅 Day-wise Itinerary</h3>', unsafe_allow_html=True)
    
    if isinstance(itinerary_data, dict):
        if 'result' in itinerary_data:
            result = itinerary_data['result']
            
            if isinstance(result, dict):
                # Handle date-based itinerary
                for day_date, activities in result.items():
                    if isinstance(activities, list):
                        st.markdown(f"**📆 {day_date}**")
                        for activity in activities:
                            st.markdown(f"""
                            <div class="activity-item">
                                {activity}
                            </div>
                            """, unsafe_allow_html=True)
            
            elif 'itinerary' in result and isinstance(result['itinerary'], list):
                # Handle day-number based itinerary
                for day_info in result['itinerary']:
                    st.markdown(f"**📆 Day {day_info.get('day', 'N/A')} - {day_info.get('date', 'N/A')}**")
                    for activity in day_info.get('activities', []):
                        st.markdown(f"""
                        <div class="activity-item">
                            {activity}
                        </div>
                        """, unsafe_allow_html=True)

# Function to display translations
def display_translations(translation_data):
    st.markdown('<h3 class="section-header">🗣️ Common Phrases</h3>', unsafe_allow_html=True)
    
    if isinstance(translation_data, dict):
        if 'result' in translation_data:
            result = translation_data['result']
            
            if isinstance(result, dict):
                # Handle direct translation dictionary
                col1, col2 = st.columns(2)
                phrases = list(result.items())
                mid_point = len(phrases) // 2
                
                with col1:
                    for eng, italian in phrases[:mid_point]:
                        st.markdown(f"""
                        <div class="phrase-item">
                            <strong>{eng}</strong><br>
                            <em>{italian}</em>
                        </div>
                        """, unsafe_allow_html=True)
                
                with col2:
                    for eng, italian in phrases[mid_point:]:
                        st.markdown(f"""
                        <div class="phrase-item">
                            <strong>{eng}</strong><br>
                            <em>{italian}</em>
                        </div>
                        """, unsafe_allow_html=True)
            
            elif 'phrases' in result and isinstance(result['phrases'], list):
                # Handle phrase list format
                col1, col2 = st.columns(2)
                phrases = result['phrases']
                mid_point = len(phrases) // 2
                
                with col1:
                    for phrase in phrases[:mid_point]:
                        st.markdown(f"""
                        <div class="phrase-item">
                            <strong>{phrase.get('english', 'N/A')}</strong><br>
                            <em>{phrase.get('italian', 'N/A')}</em>
                        </div>
                        """, unsafe_allow_html=True)
                
                with col2:
                    for phrase in phrases[mid_point:]:
                        st.markdown(f"""
                        <div class="phrase-item">
                            <strong>{phrase.get('english', 'N/A')}</strong><br>
                            <em>{phrase.get('italian', 'N/A')}</em>
                        </div>
                        """, unsafe_allow_html=True)

# Main app
def main():
    # Header
    st.markdown('<h1 class="main-header">🌍 AI Travel Partner</h1>', unsafe_allow_html=True)
    st.markdown("**Plan your perfect trip with AI assistance! Get flights, hotels, itineraries, and local phrases all in one place.**")
    
    # Sidebar for input
    with st.sidebar:
        st.header("✈️ Trip Details")
        
        # Destination input
        destination = st.text_input("📍 Destination", placeholder="e.g., Venice, Paris, Tokyo")
        
        # Date inputs
        col1, col2 = st.columns(2)
        with col1:
            start_date = st.date_input("📅 Start Date", min_value=date.today())
        with col2:
            end_date = st.date_input("📅 End Date", min_value=start_date if start_date else date.today())
        
        # Additional preferences
        st.subheader("🎯 Preferences")
        departure_city = st.text_input("🛫 Departure City (Optional)", placeholder="e.g., New York, London")
        hotel_budget = st.selectbox("🏨 Hotel Budget", ["Any", "Budget", "Mid-range", "Luxury"])
        
        # Services to include
        st.subheader("📋 Services Needed")
        need_flights = st.checkbox("✈️ Flight Booking", value=True)
        need_hotels = st.checkbox("🏨 Hotel Booking", value=True)
        need_itinerary = st.checkbox("📅 Itinerary Planning", value=True)
        need_translation = st.checkbox("🗣️ Local Phrases", value=True)
        
        # Generate button
        generate_plan = st.button("🚀 Generate Travel Plan", type="primary", use_container_width=True)
    
    # Main content area
    if generate_plan:
        if not destination or not start_date or not end_date:
            st.error("Please fill in destination and dates!")
            return
        
        # Format dates
        start_str = start_date.strftime("%d/%m/%Y")
        end_str = end_date.strftime("%d/%m/%Y")
        
        # Build query
        services = []
        if need_flights:
            services.append("flight bookings")
        if need_hotels:
            services.append("hotel bookings")
        if need_itinerary:
            services.append("day-wise itinerary")
        if need_translation:
            services.append("common local phrases")
        
        query = f"I have planned a trip to {destination} from {start_str} to {end_str}."
        if departure_city:
            query += f" I'm traveling from {departure_city}."
        if hotel_budget != "Any":
            query += f" My hotel budget preference is {hotel_budget.lower()}."
        query += f" Can you help me with {', '.join(services)}?"
        
        # Show the query being processed
        with st.expander("📝 Query being processed"):
            st.write(query)
        
        # Show loading
        with st.spinner("🔄 Planning your amazing trip... This may take a moment!"):
            result = run_async_function(query)
        
        # Display results
        if result["success"]:
            try:
                # Try to parse as JSON first
                if isinstance(result["data"], str):
                    data = json.loads(result["data"])
                else:
                    data = result["data"]
                
                # Display each section
                if need_flights and "flights" in data:
                    display_flights(data["flights"])
                
                if need_hotels and "hotels" in data:
                    display_hotels(data["hotels"])
                
                if need_itinerary and "itinerary" in data:
                    display_itinerary(data["itinerary"])
                
                if need_translation and "translations" in data:
                    display_translations(data["translations"])
                
                # Show raw data in expander
                with st.expander("🔍 View Raw Response"):
                    st.json(data)
                    
            except json.JSONDecodeError:
                # If not JSON, display as text
                st.markdown("### 📄 Travel Plan")
                st.write(result["data"])
                
        else:
            st.error(f"❌ Error generating travel plan: {result['error']}")
    
    else:
        # Welcome message when no plan is generated
        st.info("👈 Please fill in your travel details in the sidebar and click 'Generate Travel Plan' to get started!")
        
        # Show example
        with st.expander("💡 See Example"):
            st.markdown("""
            **Example Query:**
            - **Destination:** Venice
            - **Dates:** 15/11/2025 to 20/11/2025
            - **Services:** All services selected
            
            This will generate:
            - ✈️ Flight options with different airlines
            - 🏨 Hotel recommendations with ratings
            - 📅 Day-by-day itinerary for 6 days
            - 🗣️ Common Italian phrases with translations
            """)

if __name__ == "__main__":
    main()