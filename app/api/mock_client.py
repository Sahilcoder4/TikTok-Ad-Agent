import time
import random

class TikTokAdsAPI:
    """
    Mock implementation of TikTok Ads API.
    """
    
    @staticmethod
    def validate_music_id(music_id):
        """
        Simulates validating a music ID.
        """
        print(f"[API] Validating Music ID: {music_id}...")
        time.sleep(0.5) # Network latency
        
        # Mock logic: IDs starting with "valid" are valid
        if str(music_id).lower().startswith("valid"):
            return {"valid": True}
        
        return {"valid": False, "reason": "Music ID not found or rights restricted."}

    @staticmethod
    def upload_music(file_path):
        """
        Simulates music upload.
        """
        print(f"[API] Uploading file: {file_path}...")
        time.sleep(1.0)
        
        # Mock: Always succeeds and returns a mock ID
        return {"success": True, "music_id": f"valid_custom_{int(time.time())}"}

    @staticmethod
    def submit_ad(payload, access_token):
        """
        Simulates Ad Submission.
        """
        print(f"[API] Submitting Ad Payload...")
        time.sleep(1.0)
        
        # Error Injection based on Campaign Name triggers
        # Handle potential key variations from LLM
        campaign_name = payload.get("campaign_name") or payload.get("Campaign Name") or ""
        
        if "error_token" in campaign_name:
            return {"success": False, "code": 40100, "message": "Access token expired"}
        
        if "error_geo" in campaign_name:
            return {"success": False, "code": 40300, "message": "Geo-restriction: Region not allowed"}
            
        return {"success": True, "ad_id": f"ad_{int(time.time())}"}
