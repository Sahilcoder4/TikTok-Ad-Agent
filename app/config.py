import os
from dotenv import load_dotenv

load_dotenv()

TIKTOK_APP_ID = os.getenv("TIKTOK_APP_ID")
TIKTOK_APP_SECRET = os.getenv("TIKTOK_APP_SECRET")
REDIRECT_URI = "https://localhost:5000/callback"
AUTH_URL = "https://ads.tiktok.com/marketing_api/auth"

ACCESS_TOKEN_URL = "https://business-api.tiktok.com/open_api/v1.3/oauth2/access_token/"
