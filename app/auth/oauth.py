import requests
import json
import os
from app.config import TIKTOK_APP_ID, TIKTOK_APP_SECRET, REDIRECT_URI, ACCESS_TOKEN_URL
from app.utils.errors import interpret_tiktok_error

TOKEN_FILE = "token_store.json"

def get_auth_url():
    """Generates the TikTok Ads OAuth URL."""
    return f"https://ads.tiktok.com/marketing_api/auth?app_id={TIKTOK_APP_ID}&state=your_custom_state&redirect_uri={REDIRECT_URI}&rid=your_rid"

def exchange_code_for_token(auth_code):
    """Exchanges the authorization code for an access token."""
    payload = {
        "app_id": TIKTOK_APP_ID,
        "secret": TIKTOK_APP_SECRET,
        "auth_code": auth_code,
    }
    
    try:
        response = requests.post(ACCESS_TOKEN_URL, json=payload, headers={"Content-Type": "application/json"})
        data = response.json()
        
        # TikTok specific error key might be "code" != 0
        if data.get("code", 0) != 0:
            interpreted = interpret_tiktok_error(data.get("code"), data.get("message"), "Token Exchange")
            return {"error": True, "details": interpreted}
            
        return data.get("data")
    except requests.exceptions.RequestException as e:
        return {"error": True, "details": {"explanation": "Network error.", "action": "Check internet.", "raw_message": str(e)}}

def save_token(token_data):
    """Saves the token data to a local file."""
    if not token_data:
        return
    # Ensure we are saving the data dict, not the wrapper if it exists
    with open(TOKEN_FILE, "w") as f:
        json.dump(token_data, f)
    print(f"Token saved to {TOKEN_FILE}")

def load_token():
    """Loads the token from the local file."""
    if not os.path.exists(TOKEN_FILE):
        return None
    with open(TOKEN_FILE, "r") as f:
        try:
             return json.load(f)
        except json.JSONDecodeError:
            return None
