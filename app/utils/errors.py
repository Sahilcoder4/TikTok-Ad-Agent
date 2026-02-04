def interpret_tiktok_error(error_code, error_message, context="API Call"):
    """
    Interprets TikTok API errors and returns a user-friendly explanation and corrective action.
    """
    error_code = int(error_code) if error_code is not None else -1
    
    # Common TikTok Ads API Error Codes
    # Note: These are example mappings based on standard industry codes + TikTok specifics
    
    explanation = f"An unknown error occurred during {context}."
    action = "Please check the logs for more details."
    retry_possible = False

    if error_code == 40100 or error_code == 401:
        explanation = "I lost access to your account (Token Expired/Invalid)."
        action = "I need you to log in again to refresh my permissions."
        retry_possible = True 
        
    elif error_code == 40300 or error_code == 403:
        # User specifically asked for this reasoning level
        explanation = "I was blocked from submitting this ad. This often happens if the account is geo-restricted or lacks the specific 'Ads Management' permission."
        action = "Please checks if your account is allowed to target this region, or try changing the target location/music."
        retry_possible = False
        
    elif error_code == 40001 or error_code == 40002: # Invalid params
        explanation = "The ad configuration contains invalid data."
        action = "Please review your inputs (Campaign Name, IDs) and make sure they meet TikTok's requirements."
        retry_possible = False 
        
    elif "access_token" in error_message.lower() and "missing" in error_message.lower():
         explanation = "I don't have an access token yet."
         action = "Please complete the login flow so I can speak to the API."
         retry_possible = True

    return {
        "error_code": error_code,
        "raw_message": error_message,
        "explanation": explanation,
        "action": action,
        "retry_possible": retry_possible
    }
