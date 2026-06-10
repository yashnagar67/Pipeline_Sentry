import os
import requests
from dotenv import load_dotenv
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError
from typing import Optional, List, Dict, Any

load_dotenv()
slack_client = WebClient(token=os.getenv("SLACK_BOT_TOKEN"))

def send_slack_alert(triage_report: str, connector_id: str = "lymphoid_pronoun",channel_id:str=None) -> dict:
    """Sends the text triage report followed immediately by the interactive approval block kit."""
    webhook_url = os.getenv("SLACK_WEBHOOK_URL")
    if not webhook_url:
        return {"status": "failed", "data": "SLACK_WEBHOOK_URL not set."}

    # CHANNEL_ID = "U0B0QM68U4X"

    try:
        # STEP 1: Send the Gemini-generated text report first
        response_text = slack_client.chat_postMessage(
            channel=channel_id,
            text=triage_report
        )
        
        # # STEP 2: Build the structural Approve/Reject block kit payload
        # approval_blocks = [
        #     {
        #         "type": "section",
        #         "text": {
        #             "type": "mrkdwn",
        #             "text": f"❓ *Should Pipeline Sentry work on this failure for connector `{connector_id}`?*"
        #         }
        #     },
        #     {
        #         "type": "actions",
        #         "elements": [
        #             {
        #                 "type": "button",
        #                 "text": {"type": "plain_text", "text": "✔ Approve"},
        #                 "style": "primary",
        #                 "action_id": "approve_agent_run",
        #                 "value": connector_id
        #             },
        #             {
        #                 "type": "button",
        #                 "text": {"type": "plain_text", "text": "❌ Reject"},
        #                 "style": "danger",
        #                 "action_id": "reject_agent_run",
        #                 "value": connector_id
        #             }
        #         ]
        #     }
        # ]

        # # STEP 3: Send the block kit right under the text report
        # response_blocks = slack_client.chat_postMessage(
        #     channel=CHANNEL_ID,
        #     text="Action Required: Review Pipeline Failure Approval", # Fallback notifications text
        #     blocks=approval_blocks
        # )

        if response_text.status_code == 200 :
            thread_ts = response_text.get("ts")

            return {"status": "success", "data": "Both text report and approval block kit pushed to Slack.","Thread_ts":thread_ts}
        else:
            return {"status": "failed", "data": "One or both Slack deliveries returned a non-200 status."}

    except Exception as e:
        return {"status": "failed", "data": str(e)}

# send_slack_alert("""🚨 *Pipeline Sentry Triage Report* 🚨
# • *Priority:* High
# • *Root Cause:* The Fivetran GitHub connector is in a broken setup state, indicating a persistent configuration or authentication issue, likely due to invalid or expired credentials.
# • *Suggested Fix:* Re-authenticate the GitHub connector in Fivetran by updating the Personal Access Token (PAT) or Private Key.
# Dashboard URL: https://fivetran.com/dashboard/connections/lymphoid_pronoun/status?groupId=clumsy_vindictive""")


def slack_send_welcome_block(block:dict,channel_id:str=None) ->dict:
    # Regular python client, no FastAPI server needed to send!
    """
    This function allow to send the message on slack with actionable buttons.
    
    args:
    payload_json(dict): The payload to be sent to slack.
    
    returns:
    dict: return a dictionary with status and data
    status contain either success or failed message
    data contain message or error description
    """
    print("welcome kit sending")
    
    
    # payload_blocks = [
    #     {
    #         "type": "section",
    #         "text": {
    #             "type": "mrkdwn",
    #             "text": "🚨 *Pipeline Broken: GitHub Auth Failed*\nPlease provide a new Personal Access Token to heal the pipeline."
    #         }
    #     },
    #     {
    #         "type": "input",
    #         "block_id": "token_input_block",
    #         "element": {
    #             "type": "plain_text_input",
    #             "action_id": "token_input_action",
    #             "placeholder": {"type": "plain_text", "text": "Paste new GitHub PAT here..."}
    #         },
    #         "label": {"type": "plain_text", "text": "New Authentication Token"}
    #     },
    #     {
    #         "type": "actions",
    #         "block_id": "approval_buttons",
    #         "elements": [
    #             {
    #                 "type": "button",
    #                 "text": {"type": "plain_text", "text": "Approve & Fix Pipeline"},
    #                 "style": "primary",
    #                 "value": "execute_fivetran_fix",
    #                 "action_id": "approve_button_click"
    #             }
    #         ]
    #     }
    # ]
    try:
        response =slack_client.chat_postMessage(
        channel=channel_id, # Your Channel ID
        # text="Pipeline Action Required",
        blocks=block
    )
    
        if response.status_code == 200:
            print("sended successfully")
            # print("🚀 Triage report successfully pushed to Slack.")
            return {"status":"success","data":"Triage report successfully pushed to Slack."}
        else:
            # print(f"❌ Failed to send Slack alert. Status code: {response.status_code}")
            print("failed to send slack",response.status_code)
            print("response ",response.body)
            return {"status":"failed","data":"Failed to send Slack alert. Status code: "+str(response.status_code)}
    except Exception as e:
        # print(f"❌ Error connecting to Slack: {e}")
        print("error on sending slack",e)
        return {"status":"failed","data":str(e)}

    

        


def send_slack_message(
    text: str,
    user_id:str,
    blocks: Optional[List[Dict[str, Any]]] = None,
    thread_ts: Optional[str] = None,
    
) -> str:
    """
    Dispatches a text message or rich Block Kit layout card to a specified Slack channel.
    
    This tool allows the agent to communicate with human developers, post automated 
    pipeline alerts, and handle nested thread counter-replies.

    Args:
       
        text (str): The fallback text description of the message (used for notifications/screen readers).
        blocks (Optional[List[Dict[str, Any]]]): A list of structured Slack Block Kit dictionaries 
            for rendering rich UI layouts (buttons, inputs, markdown sections). Defaults to None.
        thread_ts (Optional[str]): The timestamp ID of a parent message (e.g., '1716834052.0012'). 
            If provided, forces this message to post as a nested reply inside that specific thread.

    Returns:
        str: The unique timestamp ('ts') identifier of the newly posted message, 
             which serves as the state key for tracking user interactions.

    Raises:
        RuntimeError: If the Slack API call fails due to invalid tokens, missing channel permissions,
                      or malformed Block Kit payloads.
    """
    try:
        
        # Execute the official Slack API web call
        response = slack_client.chat_postMessage(
            channel=user_id,
            text=text,
            blocks=blocks,
            thread_ts=thread_ts
        )
        
        # Return the unique message timestamp string to lock in the state key
        return str(response["ts"])

    except SlackApiError as e:
        error_message = e.response["error"]
        raise RuntimeError(f"Slack API delivery failed: {error_message}") from e