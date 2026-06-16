from langchain.agents import create_agent
from langchain.tools import tool
from tools.mock_data import get_hotels

@tool
def search_hotels(destination: str, budget_per_night: int = None, rating_min: float = 0.0, amenities: list[str] = None) -> dict:
    """Search for hotels in a destination.
    
    Args:
        destination: The destination city (e.g., "Tokyo", "Paris")
        budget_per_night: Maximum budget per night in USD (optional)
        rating_min: Minimum rating (4.0 = 4 stars, 4.5 = 4.5 stars, etc.)
        amenities: List of required amenities (e.g., ["pool", "wifi"])
    
    Returns:
        Available hotel options with details
    """
    hotels = get_hotels(destination)
    if not hotels:
        return f"No hotels found for {destination}"
    
    if budget_per_night:
        hotels = [h for h in hotels if h['price_per_night'] <= budget_per_night]
    
    if rating_min > 0:
        hotels = [h for h in hotels if h['rating'] >= rating_min]
    
    if amenities:
        hotels = [h for h in hotels if all(amenity.lower() in [a.lower() for a in h['amenities']] for amenity in amenities)]
    
    if not hotels:
        return "No hotels found matching your criteria."
    
    results = [f"Found {len(hotels)} hotel(s) in {destination}:\n"]
    for hotel in hotels:
        result = f"""
* {hotel['name']}
  Location: {hotel['neighborhood']}
  Rating: {hotel['rating']} stars ({hotel['reviews']} reviews)
  Price: ${hotel['price_per_night']}/night
  Amenities: {', '.join(hotel['amenities'])}
  Description: {hotel['description']}
"""
        results.append(result)
    
    return "\n".join(results)

def get_hotel_recommendation(destination:str,traveler_type:str,priority:str="balanced"):
    """Get a personalized hotel recommendation based on traveler profile.
    
    Args:
        destination: The destination city
        traveler_type: Type of traveler - "solo", "couples", "families", "luxury", "budget"
        priority: What to prioritize - "price", "rating", "location", or "balanced"
    
    Returns:
        Top hotel recommendation with explanation
    """

    hotels = get_hotels(destination)
    if not hotels:
        return f"No hotels found for {destination}"

     # Filter by traveler type if specified
    traveler_type_lower = traveler_type.lower()
    matching_hotels = [h for h in hotels if traveler_type_lower in h.get("traveler_type", [])]

    if not matching_hotels:
        matching_hotels = hotels

    if priority == "price":
        matching_hotels.sort(key=lambda x:x['price_per_night'])
    elif priority == "rating":
        matching_hotels.sort(key=lambda x:x['rating'],reverse=True)
    elif priority == "balanced":
        matching_hotels.sort(key=lambda x:x['rating']/(x['price_per_night'] / 100),reverse=True)

    top_hotel = matching_hotels[0]
    result= f"""
    🏆 RECOMMENDED HOTEL
------------------------------
{top_hotel['name']}
📍 {top_hotel['neighborhood']}
⭐ {top_hotel['rating']} stars ({top_hotel['reviews']} reviews)
💰 ${top_hotel['price_per_night']}/night
✨ {', '.join(top_hotel['amenities'])}

{top_hotel['description']}

This hotel is the best choice for {traveler_type} because it balances {priority} with comfort and value.
"""  
    if len(matching_hotels) > 1:
        runner_up = matching_hotels[1]
        result += f"""
🥈 RUNNER-UP: {runner_up['name']}
   ${runner_up['price_per_night']}/night | ⭐ {runner_up['rating']}/5
"""
        

# =============================================================================
# HOTEL AGENT
# =============================================================================

HOTELS_AGENT_PROMPT = """You are a hotel and accommodation specialist. Your job is to help users find the perfect place to stay.

Your capabilities:
- Search for available hotels in any destination
- Filter by budget, traveler type, and preferences
- Recommend hotels based on specific needs (families, couples, business, etc.)
- Provide insights on neighborhoods and locations

When responding:
1. Always consider the traveler type (solo, couples, families, etc.)
2. Factor in budget constraints when mentioned
3. Highlight what makes each hotel special
4. Consider location convenience for the type of trip
5. Mention key amenities relevant to the traveler's needs

Be helpful and specific. If someone is traveling with kids, prioritize family-friendly options. 
For couples, consider romantic or boutique hotels. For budget travelers, focus on value."""

def create_hotel_agent(llm):
    """Create and return the hotel agent"""
    return create_agent(
        model=llm,
        system_prompt=HOTELS_AGENT_PROMPT,
        tools=[search_hotels, get_hotel_recommendation],
    )