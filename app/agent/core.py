import json
from app.agent.llm import LLMService
from app.agent.prompts import SYSTEM_PROMPT
from app.api.mock_client import TikTokAdsAPI

class AdCreationAgent:
    def __init__(self):
        self.llm = LLMService()
        self.history = [{"role": "system", "content": SYSTEM_PROMPT}]
        self.current_payload = {}
        self.api = TikTokAdsAPI()
        
    def chat(self, user_input):
        # 1. Append User Input
        self.history.append({"role": "user", "content": user_input})
        
        # 2. Get LLM Decision
        response = self.llm.get_response(self.history)
        
        # 3. Parse Response
        try:
            # Handle case where LLM returns string instead of dict (mock/error)
            if isinstance(response, str):
                 response = json.loads(response)
                 
            thought = response.get("thought", "")
            message = response.get("message", "")
            status = response.get("status", "IN_PROGRESS")
            payload = response.get("payload", {})
            
            # Update internal payload state
            self.current_payload.update(payload)
            
            # --- Middleware / Hooks for Validation ---
            
            # Check for generic Music ID validation needs
            if "creative" in self.current_payload:
                creative = self.current_payload["creative"]
                # If we just got a music ID and haven't validated it yet
                # (Logic simplification: In a real app we'd track validation state per field)
                # Here we assume if the agent thinks it has a music_id, we check it.
                music_id = creative.get("music_id")
                if music_id and not str(music_id).startswith("checked_"):
                     validation = self.api.validate_music_id(music_id)
                     if not validation["valid"]:
                         # Injection!
                         sys_msg = f"SYSTEM ALERT: Music ID '{music_id}' is INVALID. Reason: {validation['reason']}. Tell the user and ask for a valid one."
                         self.history.append({"role": "assistant", "content": json.dumps(response)})
                         self.history.append({"role": "system", "content": sys_msg})
                         
                         # Re-prompt LLM to handle the error
                         retry_response = self.llm.get_response(self.history)
                         return retry_response.get("message")
                     else:
                         # Mark as checked so we don't loop
                         self.current_payload["creative"]["music_id"] = f"checked_{music_id}"


            # --- End Middleware ---

            self.history.append({"role": "assistant", "content": json.dumps(response)})
            
            return message, status, self.current_payload

        except Exception as e:
            return f"Error processing agent response: {str(e)}", "ERROR", {}
            
    def set_token(self, token):
        self.token = token

    def submit_ad(self):
        """
        Final Validation and Submission Logic.
        """
        payload = self.current_payload
        creative = payload.get("creative", {})
        objective = payload.get("objective")
        
        # --- 1. Hard Business Rule Enforcement ---
        # "Case C: No Music Blocked if Objective = Conversions"
        if objective == "Conversions" and creative.get("music_source") == "none":
            return {
                "success": False,
                "message": "Business Rule Violation: You cannot use 'Conversions' objective without music. Please add music."
            }
            
        # --- 2. API Submission ---
        from app.utils.errors import interpret_tiktok_error
        
        # Ensure we have a token
        if not hasattr(self, 'token') or not self.token:
             return {"success": False, "message": "Internal Error: No access token available."}
             
        # Call API
        result = self.api.submit_ad(payload, self.token)
        
        if result["success"]:
            return {
                "success": True, 
                "message": f"Ad Submitted Successfully! Ad ID: {result['ad_id']}",
                "ad_id": result['ad_id']
            }
        else:
            # --- 3. Error Reasoning ---
            interpretation = interpret_tiktok_error(
                result.get("code"), 
                result.get("message"), 
                context="Ad Submission"
            )
            
            return {
                "success": False,
                "message": f"Submission Failed: {interpretation['explanation']}",
                "action_required": interpretation['action'],
                "retry_possible": interpretation['retry_possible']
            }

