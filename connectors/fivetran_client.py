"""
Custom wrappers for Fivetran MCP tools.
Handles get_sync_status & list_logs.
"""
import requests
import os
from dotenv import load_dotenv
load_dotenv()

# 1. Correct the base API URL 
URL = "https://api.fivetran.com"

def get_broken_connectors(connector_id:str) ->dict:

    """
    This function allow to fetch the connector logs  from Fivetran.

    args:
    connector_id(str): The connector ID to get the log details from Fivetran.

    returns:
    dict: return a dictionary with status and data
        status contain either success or failed message
        data contain message or error description
     if status is success it return the connector data in JSON format else it return the error message in string format
    """
    # Retrieve the API token safely from environment variables
    auth_token = os.getenv("Base64_Encoded_apiKey")
    if not auth_token:
        print("Error: 'Base64_Encoded_apiKey' environment variable is missing.")
        return {"status":"failed","data":"Base64_Encoded_apiKey environment variable is missing."}

    # 2. Use a valid endpoint schema (e.g., /v1/connections or a specific group)
    endpoint = f"{URL}/v1/connections/{connector_id}"
    
    headers = {
        "Authorization": f"Basic {auth_token}",
        "Accept": "application/json;version=2" # Fivetran requires api versioning headers
    }
    
    # Send the request
    connectorResp = requests.get(endpoint, headers=headers)
    
    # 3. CRITICAL: Catch server errors before trying to decode JSON
    if connectorResp.status_code != 200:
        print(f"Error! API returned status code: {connectorResp.status_code}")
        print("Server Response Content:")
        print(connectorResp.text) # This will print out why it's failing
        return {"status":"failed","data":"Failed to fetch connector logs. Status code: "+str(connectorResp.status_code)}

    # Parse data safely
    try:
       
        return {"status":"success","data":connectorResp.json()}
        
            
    except requests.exceptions.JSONDecodeError:
        return {"status":"failed","data":"Failed to decode response as JSON. Content returned was not JSON format."}


