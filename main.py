from agents.triage_agent import run_triage
from fastapi import FastAPI, Request , BackgroundTasks , Response
from connectors.cloud_notifier import send_slack_alert
from typing import Dict, Any
from connectors.fivetran_client import get_broken_connectors
import httpx
from fivetran_webhook_connect import break_and_sync_pipeline


from fastapi.responses import HTMLResponse
import json
# from slack_sdk import WebClient
# from slack_sdk.errors import SlackApiError
from connectors.cloud_notifier import slack_client ,send_slack_message,slack_send_welcome_block
import os
import asyncio
from utility import save_incidents, load_incidents
# from sentry.agent import root_agent
# from google.adk.runtime.runtime import Runtime
# from google.adk.services.state.in_memory_state_service import InMemoryStateService
from sentry.runner import main as sentry_run
from dotenv import load_dotenv

load_dotenv()




app = FastAPI(title="Pipeline Sentry")


def save_current_user_user_id(user_id:str):
    data=load_incidents(DB_FILE="Workspace_token.json")
    data["current_user"]=user_id
    save_incidents(data,DB_FILE="Workspace_token.json")

async def execute_agent_pipeline(thread_key: str, user_message: Any, user_id: str = None):
    print("function execution starts!")
    incidents = load_incidents()

    incident_context = incidents.get(thread_key)
    if(incident_context is None):
        incident_context="New Message"
        
    if isinstance(user_message, dict):
        user_message = json.dumps(user_message, indent=2)

    if not user_id:
        try:
            user_id = load_incidents(DB_FILE="Workspace_token.json").get("current_user")
        except Exception:
            pass
    try:
        # Run the collaborative workflow directly via code
        # Passing the thread_key as the session_id isolates the memory for this specific crash report
        agent_response = await sentry_run(user_message, incident_context, thread_key)
        
        print(f"\n[AGENT REPLY FOR THREAD {thread_key}]:\n{agent_response}\n")
        send_slack_message(user_id=user_id, text=agent_response, thread_ts=thread_key)
    except Exception as e:
        import traceback
        print("Error in execute_agent_pipeline:")
        traceback.print_exc()

    
    






@app.get("/diagnostic")
async def run_diagnostic():
    from sentry.agent import fivetran_mcp_tools
    try:
        tools = await fivetran_mcp_tools.get_tools()
        return {
            "status": "connected",
            "tools": [t.name for t in tools]
        }
    except Exception as e:
        import traceback
        return {
            "status": "error",
            "error": str(e),
            "type": type(e).__name__,
            "traceback": traceback.format_exc()
        }


@app.get("/")
def read_root():
    incident=load_incidents()
    incident["1716834052.001"]={
    "connector_id": "necklaesh_king",
    "connector_type": "github_source",
    "error_type": "401_unauthorized",
    "status": "AWAITING_REMEDIATION",
    "created_at": "2026-05-31T23:59:00Z"
  }

    save_incidents(incident)
   
    return {"message": "Welcome to Pipeline Sentry"}


last_processed_webhook = {}

async def process_fivetran_webhook_bg(payload: dict):
    try:
        connector_id = payload.get("connector_id")
        destination_group_id = payload.get("destination_group_id")
        dashboard_url = f"https://fivetran.com/dashboard/connections/{connector_id}/status?groupId={destination_group_id}"

        response = get_broken_connectors(connector_id)
        fivetran_details = response.get("data", {})
        
        AI_response = run_triage(fivetran_details, dashboard_url)
        print("Here is response by AI:", AI_response)
        user_id = load_incidents(DB_FILE="Workspace_token.json").get("current_user")
        data = send_slack_alert(AI_response, channel_id=user_id)
        thread_ts = data.get("Thread_ts")
        
        incidents = load_incidents()
        incidents[thread_ts] = {
            "connector_id": connector_id,
            "connector_type": payload.get("connector_type"),
            "error_type": payload.get("data", {}).get("taskType"),
            "reason": payload.get("data", {}).get("reason"),
            "report": AI_response,
            "created_at": payload.get("created_at"),
            "replying_thread_id": thread_ts
        }
        save_incidents(incidents)

        await execute_agent_pipeline(thread_ts, payload)
        print("Successfully sent to Slack!")
    except Exception as e:
        import traceback
        print(f"Error in process_fivetran_webhook_bg: {e}")
        traceback.print_exc()

@app.post("/webhook/fivetran/")
async def handle_fivetran_webhook(payload: dict, background_tasks: BackgroundTasks):
    try:
        import time
        print("Here is payload:", payload)
        connector_id = payload.get("connector_id")
        print("Here is connector_id:", connector_id)

        # 1. Safer check using .get() chained together
        if payload.get("data", {}).get("status") == "FAILURE_WITH_TASK":
            if connector_id:
                now = time.time()
                last_time = last_processed_webhook.get(connector_id, 0)
                if now - last_time < 30: # 30 seconds deduplication window
                    print(f"Skipping duplicate webhook for connector {connector_id} (processed {now - last_time:.1f}s ago)")
                    return {"message": "Duplicate webhook ignored"}
                last_processed_webhook[connector_id] = now
            
            background_tasks.add_task(process_fivetran_webhook_bg, payload)
            print("Scheduled webhook processing in background.")
        else:
            print("No need to send to Slack.")
            
    except Exception as e:
        print(f"Unable to process, got error: {e}")
        
    # 2. Always send a response back immediately so Fivetran doesn't think the request timed out
    return {"message": "Webhook processed successfully"}


@app.post("/slack/events")
async def handle_slack_replies(request: Request, background_tasks: BackgroundTasks):
    payload = await request.json()
    if payload.get("type") == "url_verification":
        return Response(content=payload.get("challenge"), media_type="text/plain")
    event = payload.get("event", {})
    # print("Here is event:", event)
    user_id = event.get("user")
    print("Here is user_id:", user_id)
    
    
    
    # Catch human replies inside your tracking thread
    # print(event)
    # if event.get("type") == "message" and "thread_ts" in event and not event.get("bot_id"):
   
    
    if event.get("type") == "message" and ("thread_ts" in event or "ts" in event) and not event.get("bot_id"):
        thread_key = (event.get("thread_ts") or event.get("ts"))
        user_message = event["text"]
        print("Here is thread_key:", thread_key)
        print("Here is user_message:", user_message)
        # Verify this thread matches an open crash report in your file
        incidents = load_incidents()
        if thread_key in incidents:
            # Handoff to background task so Slack doesn't time out (3-second limit)
            background_tasks.add_task(execute_agent_pipeline, thread_key, user_message,user_id)
        else:
            incidents[thread_key]={
                "connector_id": "UNKNOWN_MANUAL_TRIAGE",
                
                "error_type": "USER_DIRECT_INQUIRY",
               
                "status": "ACTIVE_INVESTIGATION",

                "replying_thread_id":thread_key
            }
            save_incidents(incidents)
            background_tasks.add_task(execute_agent_pipeline, thread_key, user_message,user_id)
    
    # 2. TRIGGER: When a judge joins your presentation channel
    if event.get("type") == "app_home_opened":
        channel_id = event.get("channel")
        user_id = event.get("user")
        incidents=load_incidents("Workspace_token.json")
        if "greeted_user" not in incidents:
            incidents["greeted_user"] = []
        if user_id in incidents["greeted_user"]:
            return
        
        print("app_home_opened")
        # 3. Formulate a highly visual instruction card using Slack Block Kit
        welcome_blocks = [
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"👋 *Welcome <@{user_id}> to the AI Pipeline Sentry Demo!* 🚀\n\nYou are about to test a cloud-native autonomous remediation agent built with the Google ADK framework."
                }
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": (
                        "📝 *HOW TO TEST THE DEMO:*\n"
                        "1️⃣ Type `/break-pipeline` right here in the chat to simulate a Fivetran outage.\n"
                        "2️⃣ Our Sentry Agent will instantly intercept the failure and sound the alarm.\n"
                        "3️⃣ When requested, reply to the agent's thread with the *Valid Fix Token* below to authorize a repair."
                    )
                }
            },
            {
                "type": "context",
                "elements": [
                    {
                        "type": "mrkdwn",
                        "text": f"🔑 *YOUR VALID REPAIR TOKEN:* `ghp_PLACEHOLDER_TOKEN_FOR_PIPELINE_SENTRY_DEMO_TESTING` (Copy this now!)"
                    }
                ]
            }
        ]
        
        # 4. Push the instructions natively to the channel via your cloud notifier
        print("sending welcome it to slack")
        slack_send_welcome_block(welcome_blocks,channel_id)
        incidents["greeted_user"].append(user_id)
        save_incidents(data=incidents,DB_FILE="Workspace_token.json")
        
        
   



            
    return {"status": "ok"}  




@app.get("/slack-redirect")
async def handle_slack_oauth_redirect(code: str, state: str = None):
    """Handles the OAuth install exchange when a judge clicks 'Allow'"""
    
    client_id = os.getenv("SLACK_CLIENT_ID")
    client_secret = os.getenv("SLACK_CLIENT_SECRET")
    # CRITICAL: Dynamically grab or hardcode your live Cloud Run URL
    live_redirect_url = "https://484a-157-48-81-61.ngrok-free.app/slack-redirect" 

    url = "https://slack.com/api/oauth.v2.access"
    WORKSPACE_TOKENS = {}
    
    # Passing 'redirect_uri' resolves the 302 rejection loop
    payload = {
        "client_id": client_id,
        "client_secret": client_secret,
        "code": code,
        "redirect_uri": live_redirect_url  # MUST MATCH SLACK DASHBOARD EXACTLY
    }
    
    headers = {
        "Content-Type": "application/x-www-form-urlencoded",
        "User-Agent": "FastAPI-Hackathon-Agent/1.0"
    }
    
    async with httpx.AsyncClient() as client:
        response = await client.post(url, data=payload, headers=headers)
        res_data = response.json()
        print("here is resdata",res_data)
        
    if res_data.get("ok"):
        new_bot_token = res_data.get("access_token")
        user_id = res_data.get("authed_user", {}).get("id")
        
        # CRITICAL: Dynamically save the new token for this specific workspace
        incidents=load_incidents(DB_FILE="Workspace_token.json")
        incidents[user_id]=new_bot_token
        save_incidents(incidents,DB_FILE="Workspace_token.json")

        print(f"🚀 SAVED TOKEN FOR TEAM {user_id}: {new_bot_token}")
        return HTMLResponse(content="<h1>🎉 Installation Successful! You can close this tab and open Slack.</h1>", status_code=200)
    else:
        return HTMLResponse(content=f"<h2>Failed</h2><p>{res_data.get('error')}</p>", status_code=400)




@app.post("/slack-commands")
async def handle_slash_command(request: Request,background_tasks:BackgroundTasks):
    form_data = await request.form()
    
    command = form_data.get("command")
    channel_id = form_data.get("channel_id")
    user_id = form_data.get("user_id")

    if command == "/break-pipeline":
        
        # 1. Force the ADK agent to intentionally break the connector token via MCP
        break_instruction = (
            f"COMMAND: User <@{user_id}> triggered a manual testing failure. "
            f"Target connection ID 'lymphoid_pronoun'. Execute 'modify_connection' "
            f"and intentionally overwrite the config token with 'ghp_BROKEN_TOKEN' to break the sync."
        )
        
        # This will execute completely on the cloud server using local stdio uvx process
       
        
        # 2. Drop a clean message in the channel acknowledging the crash
        alert_blocks = [
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"💥 *CRITICAL:* Pipeline breakdown initiated by <@{user_id}>!\n Sentry Coordinator agent has locked the thread. Fivetran connection is throwing authentication errors."
                }
            }
        ]
        # send_slack_welcome(alert_blocks)
        try:
         background_tasks.add_task(break_and_sync_pipeline)
         background_tasks.add_task(slack_send_welcome_block,alert_blocks,channel_id)
         background_tasks.add_task(save_current_user_user_id,user_id)

         print("send on slack")

        except Exception as e:
            print("errir",e)
        
        return Response(status_code=200)

    return Response(status_code=200)