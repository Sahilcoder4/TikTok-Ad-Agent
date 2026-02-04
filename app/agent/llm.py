import os
import json
import requests

class LLMService:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY") # Or generic
        self.provider = "mock" if not self.api_key else "openai"
        
    def get_response(self, messages):
        if self.provider == "mock":
            return self._mock_response(messages)
        
        # Simple OpenAI call implementation
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": "gpt-4-turbo-preview", # or compatible
            "messages": messages,
            "response_format": {"type": "json_object"}
        }
        
        try:
            resp = requests.post("https://api.openai.com/v1/chat/completions", json=payload, headers=headers)
            resp.raise_for_status()
            content = resp.json()["choices"][0]["message"]["content"]
            return json.loads(content)
        except Exception as e:
            return {
                "thought": f"LLM Error: {str(e)}",
                "message": "I encountered an error connecting to my brain. Please check your API key.",
                "status": "ERROR",
                "payload": {}
            }

    def _mock_response(self, messages):
        """Simple mock loop for testing without API key"""
        last_user_msg = messages[-1]["content"].lower()
        
        # Very dumb logic just to prove flow works if no key
        return {
            "thought": "Mock mode active. Responding blindly.",
            "message": "I am in MOCK MODE (No API Key). Please set OPENAI_API_KEY to Test intelligence. What is your Campaign Name?",
            "status": "IN_PROGRESS",
            "payload": {}
        }
