from flask import Flask, request
from app.auth.oauth import exchange_code_for_token, save_token

app = Flask(__name__)

@app.route('/callback')
def callback():
    auth_code = request.args.get('auth_code')
    if not auth_code:
        return "Error: No auth_code provided", 400
    
    result = exchange_code_for_token(auth_code)
    
    if "error" in result:
        return f"Error exchanging token: {result['message']} (Code: {result.get('code')})", 400
    
    save_token(result)
    return "Authentication successful! You can close this window and return to the CLI."

def run_server():
    # Running with adhoc SSL context to support HTTPS (required by TikTok)
    # The browser will show a warning (Self-signed cert), but it allows the OAuth flow to complete.
    try:
        app.run(port=5000, ssl_context='adhoc')
    except TypeError:
        # Fallback if pyopenssl isn't installed, though we added it to requirements
        print("\n[WARNING] failing to start HTTPS server. Starting HTTP. Link in portal might fail.")
        app.run(port=5000)


if __name__ == "__main__":
    run_server()
