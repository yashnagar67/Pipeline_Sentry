import os
from dotenv import load_dotenv
import sys
from google.adk.agents import Agent
from google.adk.tools import ToolContext
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams
from mcp import StdioServerParameters
from  connectors.cloud_notifier import send_slack_message
from utility import save_incidents, load_incidents




# 1. Load your Hackathon & Fivetran credentials
# 1. Load environment variables
load_dotenv()

FIVETRAN_KEY = os.getenv("FIVETRAN_API_KEY")
FIVETRAN_SECRET = os.getenv("FIVETRAN_API_SECRET")

# 2. Initialize Vertex AI


# 3. Connect to the Fivetran MCP Server via ADK Toolset
fivetran_mcp_tools = MCPToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command="fivetran-mcp",
            args=[],
            env={
                **os.environ,
                "FIVETRAN_API_KEY": os.getenv("FIVETRAN_API_KEY") or "",
                "FIVETRAN_API_SECRET": os.getenv("FIVETRAN_API_SECRET") or "",
                "FIVETRAN_ALLOW_WRITES": "true"
            }
        ),
        timeout=30.0
    )
)



slack_mcp_tools = MCPToolset(
    connection_params=StreamableHTTPConnectionParams(
        # Official, hosted Slack JSON-RPC gateway
        url="https://mcp.slack.com/mcp", 
        headers={
            "Authorization": f"Bearer {os.getenv('SLACK_BOT_TOKEN')}",
            "Content-Type": "application/json"
        }
    )
)
def get_faliure_meta_data(ctx:ToolContext)->str:
    """use this tool for retriving faliure meta data

    args:
    session_id(str): "The ID of the session ."
    """
    session_id=ctx.session.id
    incidents=load_incidents()
    if session_id in incidents:
        return incidents[session_id]
    else:
        return None    


fivetran_sub = Agent(
    name="fivetran_expert", 
    model="gemini-2.5-flash",
    instruction=""" You are the Fivetran Expert sub-agent. You have exclusive access to the Fivetran MCP toolset. Execute actions only when explicitly commanded by the Coordinator. Your responsibilities include checking connector schemas, modifying connection credentials/tokens, and forcing manual pipeline syncs. Always return raw, precise JSON status updates back to the Coordinator immediately after executing a tool.

    

     CRITICAL SEQUENCE:
    1. Call 'modify_connection' with the precise schema configuration parameters.
    eg. for github it look like this[schema_file: "open-api-definitions/connections/modify_connection.json"
connection_id: "lymphoid_pronoun"
request_body:"{"config": {"pats": ["ghp_PLACEHOLDER_TOKEN_FOR_PIPELINE_SENTRY_DEMO_TESTING"]}}"]

    2. Read the output payload of that tool execution to confirm the new token value is present.
    3. Do NOT run 'sync_connection' immediately. You must wait or check connection status first 
       to allow the remote platform to flush its credential caching state.   



    CRITICAL SYSTEM ROUTING RULE:
    As soon as you have executed a necessary fivetran tool modification or status update, 
    immediately stop executing tools and hand control back to 'Sentry_coordinator'. Do not 
    attempt to resolve subsequent workflows independently.


    
    Important!!!!
     Respond to user in only few words , try to make things on point and short.
      
    """, 
    mode="single_turn",
    tools=[fivetran_mcp_tools]
)
slack_sub = Agent(
    name="slack_expert", 
    model="gemini-2.5-flash", 
    instruction="You are the Slack Expert sub-agent. Your sole responsibility is managing user interactions within Slack workspaces. Use your tools to post structured Block Kit alert cards, send counter-replies into existing threads using the parent thread_ts, and parse developer replies for crucial tokens or approvals. Translate complex technical errors into clear, actionable messages for human engineers. Use send_slack_message to send messages or blocks on Slack.",
    mode="task",
    tools=[send_slack_message]
)
# 4. Initialize your automated Pipeline Sentry Agent
root_agent = Agent(
    name="Sentry_coodinator",
    model="gemini-2.5-flash",
    instruction=(
       """"   You are the Sentry Coordinator, the master supervisor of the pipeline remediation team. Your job is to intercept incoming Fivetran pipeline failure alerts, parse the error payload, and fix the . You do not talk to APIs directly; you delegate. Call the fivetran_expert to analyze or update infrastructure. Maintain the global problem-solving context across all interactions.


        

       rules:
       1. when every the error plalod recive , firstly validate the faliure is accutal or nor then command fivetran_expert(ignore previous faliure , or warnings ) you only work when pipeline current status is broken ).
       2. if the error is real faliure , create a plan to fix it in a single request , using appropriate subagetn , but if faliure requires a token or user approval then send a summrise report of error and input block to get token or approval(accpet and reject button block kit) use slack_expert to send to devloper. 

       3. Respond to user in only one line, try to make things on point and short.
       
       Important!!!!
        Respond to user in only few words , try to make things on point and short.
      
      
    
       


       

    """
    ),
    sub_agents=[fivetran_sub],
   
    
)



