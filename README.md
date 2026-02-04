# TikTok Ad Agent

## Project Overview
This is an AI-powered agent designed to help users create valid TikTok Ad configurations through a conversational interface. It abstracts the complexity of the TikTok Marketing API by:
*   Collecting ad details conversationally.
*   Enforcing strict business rules (e.g., Music requirements) before submission.
*   Handling complex API errors (like OAuth expiry or Geo-restrictions) with human-friendly reasoning.

## Architecture
The agent operates on a **System-in-the-Loop** architecture:
1.  **User Input** is sent to the LLM (OpenAI/Mock).
2.  **Internal Monologue**: The Agent generates a "thought" (hidden) to reason about validation, and a "message" (visible) for the user.
3.  **Middleware Validation**: Before responding, the Python core intercepts specific fields (like `Music ID`) to validate them against a Mock TikTok API.
4.  **State Management**: The agent maintains a cumulative JSON payload, separating the conversation history from the technical ad configuration.

## Setup & Mocks

1.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Environment Configuration**:
    Create a `.env` file:
    ```env
    TIKTOK_APP_ID=your_app_id
    TIKTOK_APP_SECRET=your_app_secret
    OPENAI_API_KEY=your_openai_key  # Optional: Leave blank to use Mock Mode
    ```
    > **Note on Mocks**: If you do not provide an `OPENAI_API_KEY`, the agent will automatically switch to **Mock Mode**, where it simulates intelligence for testing purposes.
    > Similarly, the TikTok API calls (Upload, Validation) are currently mocked in `app/api/mock_client.py` to allow you to test the flow without spending real ad budget.

3.  **Run the Agent**:
    ```bash
    python run_agent.py
    ```

## Business Rule Enforcement
The agent enforces critical business logic, specifically **Music Logic**:
*   **Prompt Guardrails**: The System Prompt explicitly instructs the LLM that "No Music" is **BLOCKED** if the objective is 'Conversions'.
*   **Code Guardrails**: We have a hard check in `app/agent/core.py` (`submit_ad`) that rejects the payload if this combination is detected, ensuring the API is never called with invalid data.
*   **Music ID Validation**: When a user provides a Music ID, the agent automatically "calls" the API to check its rights.

## Prompt Design explanation
### 1. Structured Output
To ensure the final ad payload is always valid, the agent is instructed to output strictly in JSON format.
-   **Why**: Preventing "chatty" or unstructured text ensures the downstream API connector can always parse the payload reliably.
-   **Implementation**: See `app/agent/prompts.py` (`Response Format` section).

### 2. Separation of Concerns (Reasoning Loop)
The JSON output separates internal reasoning from user-facing messages:
```json
{
  "thought": "User selected 'Conversions' but has no music. I must block this.",
  "message": "For Conversion campaigns, you must select music. Do you want to upload one?",
  "payload": { ... }
}
```

## API Failure Reasoning
The agent uses an error interpreter (`app/utils/errors.py`) to map status codes (401, 403) to human-understandable concepts (e.g., "Geo-restriction detected") and suggests specific actions (e.g., "Try a different region").

