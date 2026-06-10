import json
import os
from google import genai
from google.genai import types
from dotenv import load_dotenv
load_dotenv()

# Initialize Vertex AI (Ensure your GOOGLE_APPLICATION_CREDENTIALS env var is set)
client = genai.Client(vertexai=True,
                       project=os.getenv('GOOGLE_CLOUD_PROJECT'),
                       location=os.getenv('GOOGLE_CLOUD_LOCATION'))

# Define the precise system instruction for the Triage Engine
SYSTEM_INSTRUCTION = """
You are the Triage Brain for Pipeline Sentry. Your job is to analyze Fivetran error payloads and generate an immediate response plan.

Classify the incoming JSON into one of two categories:
1. Transient Errors (e.g., 500, Network Timeout, Rate Limits):
   - Set Priority to Medium/Low.
   - Suggest an automated retry window.
2. Fatal Errors (e.g., 401 Unauthorized, Expired Keys, Schema Drifts):
   - Set Priority to High.
   - Require immediate human rotation or configuration updates.
3. with the content we also provide the redicrect url {dashboard_url} you  need to provide it in the end of report or else where  you can use it to redirect the user to the dashboard.

You must strictly output your response using the following Slack-ready format:
🚨 *Sentry Alert:*
 [Short, plain-English summary of what broke]. 
 *Fix:* [Actionable, specific next step,very short].
"""

def run_triage(payload: dict,dashboard_url:str):
    # 1. Load the mock data we built in the last step
    # with open("tests/mock_error.json", "r") as f:
    #     mock_data = f.read()
    # mock_data=connector_data
    
    # 2. Instantiate Gemini
    fivetran_details=json.dumps(payload)
    response =  client.models.generate_content(
        model="gemini-2.5-flash-lite",
        contents=fivetran_details + "\n" + f"You can find the dashboard url here:{dashboard_url}",
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            temperature=0.2
        )
    )
    
   
    return response.text

