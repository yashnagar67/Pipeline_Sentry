import requests
from requests.auth import HTTPBasicAuth
from dotenv import load_dotenv
import os
load_dotenv()

# 1. Your Fivetran Credentials
API_KEY = os.getenv("FIVETRAN_API_KEY")
API_SECRET = os.getenv("FIVETRAN_API_SECRET")

# 2. Your Full ngrok Webhook URL
AGENT_WEBHOOK_URL = 'https://31e3-157-48-81-88.ngrok-free.app/webhook/fivetran/'
# AGENT_WEBHOOK_URL = 'https://pipeline-sentry-pb7dpmencq-uc.a.run.app/webhook/fivetran/'

# 3. Fivetran API Endpoint
url = "https://api.fivetran.com/v1/webhooks/account"
# url = "https://api.fivetran.com/v1/webhooks/"
# url = "https://api.fivetran.com/v1/webhooks/betrothed_hurriedly"
# url = "https://api.fivetran.com/v1/webhooks/fished_talking/test"

# 4. Payload instructions
payload = {
    "url": AGENT_WEBHOOK_URL,
    "events": ["sync_end"], 
    "active": True
}
# payload = {
    
#     "event": "sync_end", 
    
# }

# 5. Send it!
# response = requests.post(
#     url,
#     auth=HTTPBasicAuth(API_KEY, API_SECRET),
#     json=payload
# )

# print(f"Status Code: {response.status_code}")
# print(response.json())




import os
import requests
from requests.auth import HTTPBasicAuth

# 1. Configuration variables
# Generate API credentials from your Fivetran account settings
FIVETRAN_API_APIKEY = os.getenv("FIVETRAN_API_KEY") 
FIVETRAN_API_SECRET = os.getenv("FIVETRAN_API_SECRET")
# Find your 5-letter/number Connector ID in the Setup tab of your Fivetran Dashboard
CONNECTOR_ID = "activate_ducky"

BASE_URL = f"https://api.fivetran.com/v1/connections/{CONNECTOR_ID}"

def break_and_sync_pipeline():
    print(f"🔄 Executing /break-pipeline for connector: {CONNECTOR_ID}")
    
    # 2. Corrupt the Github PAT using the 'Update a Connection' endpoint
    # Source: https://fivetran.com/docs/rest-api/api-reference/connections/modify-connection
    payload = {
        "config": {
             "pats": ["ghp_PLACEHOLDER_TOKEN_FOR_PIPELINE_SENTRY_DEMO_TESTING"]  # Sabotaged token
        }
    }
    
    auth = HTTPBasicAuth(FIVETRAN_API_APIKEY, FIVETRAN_API_SECRET)
    
    print("🔹 Modifying Github PAT to a broken token...")
    update_response = requests.patch(BASE_URL, json=payload, auth=auth)
    
    if update_response.status_code != 200:
        print(f"❌ Failed to update connector configuration: {update_response.text}")
        return
        
    print("✅ Configuration modified. Token is now invalid.")
    
    # 3. Instantly force a manual sync to trigger the failure state
    # Source: 

    sync_url = f"{BASE_URL}/force"
    
    print("🔹 Triggering manual sync run to force-fail the connector...")
    sync_response = requests.post(sync_url, auth=auth)
    
    if sync_response.status_code == 200:
        print("🚀 Success! Manual sync triggered. Pipeline Sentry should see a failure soon.")
    elif sync_response.status_code == 409:
        print("⚠️ A sync is already running. Wait for it to finish or fail automatically.")
    else:
        print(f"❌ Failed to trigger manual sync: {sync_response.text}")

if __name__ == "__main__":
    break_and_sync_pipeline()
