import sys
import json
import threading
import time
import webbrowser
from app.auth.server import run_server
from app.auth.oauth import get_auth_url, load_token

def start_oauth_flow():
    print("Starting TikTok OAuth flow...")
    
    # Start the Flask server in a separate thread
    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()
    
    # Give server a moment to start
    time.sleep(1)
    
    auth_url = get_auth_url()
    print(f"\nPlease open this URL in your browser to authorize:\n{auth_url}\n")
    print("(Note: If your browser warns you about 'Your connection is not private', click Advanced -> Proceed to localhost)")
    
    webbrowser.open(auth_url)
    
    print("Waiting for callback... (Press Ctrl+C to cancel)")
    # Keep main thread alive
    try:
        while True:
            time.sleep(1)
            # In a real app we'd check checking if token file is created/updated
            token = load_token()
            if token:
                print("\nToken found! Authentication probably successful.")
                break
    except KeyboardInterrupt:
        print("\nOperation cancelled.")
        sys.exit(0)

def main():
    print("Welcome to TikTok Ad Agent CLI")
    print("------------------------------")
    
    token = load_token()
    if not token:
        print("No access token found.")
        print("1. Authenticate with TikTok")
        print("2. Bypass (Testing Mode - Mock Token)")
        choice = input("Select an option (1/2): ")
        
        if choice == "2":
             token = {"access_token": "mock_bypass_token", "advertiser_id": "12345"}
             print("[TEST MODE] Using mock token.")
        else:
            start_oauth_flow()
            # Reload token after flow
            token = load_token()
            
    if token:
        print("Access token found/generated. Ready to proceed with Ad Creation.")
        
        from app.agent.core import AdCreationAgent
        agent = AdCreationAgent()
        agent.set_token(token)
        
        print("\nAgent: Hello! I'm here to help you create a TikTok Ad. What is the name of your campaign?")
        
        while True:
            try:
                user_input = input("You: ")
                if user_input.lower() in ["exit", "quit"]:
                    break
                    
                message, status, payload = agent.chat(user_input)
                print(f"Agent: {message}")
                
                if status == "COMPLETED":
                    print("\n--- Ad Configuration Finalized ---")
                    print(json.dumps(payload, indent=2))
                    
                    print("\nAgent: Submitting your ad to TikTok...")
                    result = agent.submit_ad()
                    
                    if result["success"]:
                        print(f"\n[SUCCESS] {result['message']}")
                        break
                    else:
                        print(f"\n[FAILURE] {result['message']}")
                        print(f"Action Required: {result.get('action_required')}")
                        if result.get("retry_possible"):
                            print("Agent: Let's try to fix this. (Returning to conversation...)")
                            # In a real loop we'd feed this back to the LLM to ask the user to fix it
                            # For this CLI demo we just continue the loop
                        else:
                            print("Agent: Fatal error. Cannot proceed.")
                            break

                    
            except KeyboardInterrupt:
                break


if __name__ == "__main__":
    main()
