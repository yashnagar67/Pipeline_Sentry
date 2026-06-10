
import asyncio
from google.adk.agents import LlmAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from google.adk.agents import Agent
from sentry.agent import root_agent
from connectors.cloud_notifier import send_slack_message
from dotenv import load_dotenv
load_dotenv()
# 1. Create a simple, single helper agent using LlmAgent



# 2. Setup the required Session Storage and Execution Runner

APP_NAME="Pipeline-Sentry"
SESSION_ID="session_1"
USER_ID="senthil"
session_service = InMemorySessionService()
runner = Runner(
    agent=root_agent,
    session_service=session_service,
    app_name=APP_NAME
)
session_created=False

async def main(query,context,session_id=None):
    global session_created
    intial_state={
       "Faliure_meta_data":context,
       "username":"yashnagar",
       "connection_id":session_id,

    }
    current_session= await session_service.get_session(
        app_name=APP_NAME,
        session_id=session_id,
        user_id=USER_ID,
       
    ) 
    # print("current session:",current_session)
    
    if(current_session is None):
        print("session not found start creating")
        session=await session_service.create_session(
            app_name=APP_NAME,
            session_id=session_id,
            user_id=USER_ID,
            state=intial_state
            

        )
        query=f"Context : {context} , user query:{query}"
        print("session created")
        session_created=True

    current_session= await session_service.get_session(
        app_name=APP_NAME,
        session_id=session_id,
        user_id=USER_ID,
       
    ) 
    print(current_session.state['Faliure_meta_data'])
        

    print("🚀 Running single agent request...  query :",query)
    
    # Define your structured user message

    new_message = types.Content(
        role="user",
        parts=[types.Part(text=query)   ]
    )
    final_response=""
    # 3. Stream response events asynchronously using the Runner pattern

    async for event in runner.run_async(
        user_id=USER_ID,
        session_id=session_id,
        new_message=new_message,
    ):
        if event.is_final_response():
            if event.content and event.content.parts:
                print(f"\n🏁 [RESPONSE]: {event.content.parts[0].text} ")
                final_response=event.content.parts[0].text
                print("execution done")
                break
                
    return final_response

if __name__ == "__main__":
    # Always run the main entry point inside an event loop
    while True:
        query=input("you: ")

        asyncio.run(main(query))
