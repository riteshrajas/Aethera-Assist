"""
Utilities for providing system context to agents
"""

from datetime import datetime
import pytz
import socket
import requests
from typing import Dict, Any

def get_system_context() -> Dict[str, Any]:
    """
    Get current system context including date, time, timezone, and location
    """
    now = datetime.now()
    
    # Get timezone
    try:
        local_tz = datetime.now().astimezone().tzinfo
        timezone_name = str(local_tz)
    except:
        timezone_name = "UTC"
    
    # Try to get location from IP (using a free service)
    location_info = {}
    try:
        # Get public IP
        ip_response = requests.get('https://api.ipify.org?format=json', timeout=2)
        ip = ip_response.json().get('ip', 'Unknown')
        
        # Get location from IP
        loc_response = requests.get(f'https://ipapi.co/{ip}/json/', timeout=2)
        loc_data = loc_response.json()
        
        location_info = {
            "city": loc_data.get('city', 'Unknown'),
            "region": loc_data.get('region', 'Unknown'),
            "country": loc_data.get('country_name', 'Unknown'),
            "timezone": loc_data.get('timezone', timezone_name),
            "ip": ip
        }
    except:
        # Fallback if location service fails
        location_info = {
            "city": "Unknown",
            "region": "Unknown", 
            "country": "Unknown",
            "timezone": timezone_name,
            "ip": "Unknown"
        }
    
    # Get computer name
    try:
        hostname = socket.gethostname()
    except:
        hostname = "Unknown"
    
    context = {
        "current_datetime": now.isoformat(),
        "current_date": now.strftime("%Y-%m-%d"),
        "current_time": now.strftime("%H:%M:%S"),
        "day_of_week": now.strftime("%A"),
        "month": now.strftime("%B"),
        "year": now.year,
        "timezone": timezone_name,
        "hostname": hostname,
        "location": location_info
    }
    
    return context

def format_context_for_prompt(context: Dict[str, Any]) -> str:
    """
    Format system context into a readable string for agent prompts
    """
    loc = context["location"]
    
    prompt = f"""
SYSTEM CONTEXT (Current Information):
- Date & Time: {context['day_of_week']}, {context['current_date']} at {context['current_time']}
- Timezone: {context['timezone']}
- Location: {loc['city']}, {loc['region']}, {loc['country']}
- Device: {context['hostname']}

Use this information to understand temporal context (dates, times, "today", "tomorrow", etc.).
""".strip()
    
    return prompt
