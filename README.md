# Pipeline Sentry 🛡️

**An Autonomous, Self-Healing First Responder Agent for Data Pipelines.**  
*Built with the Google ADK Framework & Vertex AI for the Google Cloud Agent Builder Hackathon.*

### 📺 Videos & Walkthroughs

| 💡 Project Overview | 🛠️ Interactive Testing Walkthrough |
| :---: | :---: |
| [![Pipeline Sentry Project Overview](https://img.youtube.com/vi/OGlqw4Vl5lM/0.jpg)](https://youtu.be/OGlqw4Vl5lM) | [![Pipeline Sentry Testing Walkthrough](https://img.youtube.com/vi/ZhIeViR-CFQ/0.jpg)](https://youtu.be/ZhIeViR-CFQ) |

---

## 🚨 The Problem
Data engineers suffer from alert fatigue. When a data pipeline fails in the middle of the night due to a trivial issue—such as an expired API credential or personal access token (PAT)—on-call engineers shouldn't have to wake up just to rotate a secret and manually restart a sync. 

## 🤖 The Solution
**Pipeline Sentry** acts as an autonomous First Responder. It intercepts sync failures, triages root causes using LLM-based diagnosis, coordinates remediation with human authorization, and automatically resolves credential outages using the **Model Context Protocol (MCP)**.

```mermaid
graph TD
    A[Fivetran Sync Failure] -->|Webhook| B(FastAPI Endpoint)
    B -->|Instantly returns 200 OK| A
    B -->|FastAPI BackgroundTask| C[Triage Agent: Gemini 2.5 Flash-Lite]
    C -->|Analyze Logs & Suggest Fix| D[Send Slack Thread Alert to Dev]
    E[User enters Slack App Home] -->|Triggers App Home Event| F[Send Actionable Demo instructions]
    G[User types /break-pipeline] -->|Simulates Outage| H[Invalidate GitHub PAT in Fivetran & Force Sync]
    I[User replies to Slack Alert Thread with Valid PAT] -->|Slack Event| J[FastAPI /slack/events]
    J -->|Run Agent Loop| K[Sentry Coordinator Agent]
    K -->|Delegate remediation| L[Fivetran Expert Sub-Agent]
    L -->|Call MCP Tool: modify_connection| M[Fivetran MCP Server]
    M -->|Updates PAT & restarts sync| N[Fivetran Connector Status Healed]
    N -->|Report success| O[Slack Thread Reply Confirming Fix]
```

---

## ⚙️ How It Works

1. **Detect**: Intercepts sync failure webhooks from Fivetran. The API endpoint features a **30-second in-memory deduplication cache** and utilizes **FastAPI BackgroundTasks** to immediately return `200 OK` responses, bypassing webhook timeouts and preventing duplicate alerts.
2. **Diagnose**: Runs the raw Fivetran error payload through a **Triage Agent** powered by `gemini-2.5-flash-lite` on Vertex AI to classify the error (Transient vs. Fatal) and generate a clean Slack alert summarizing the breakdown and fix.
3. **Authorize**: Slack alerts are sent to the developer's channel. Pipeline Sentry locks the Slack thread, waiting for human confirmation/credentials.
4. **Self-Heal**: Upon receiving the correct fix token in the Slack thread, the **Sentry Coordinator** (`gemini-2.5-flash`) delegates the remediation to the **Fivetran Expert Sub-agent**, which connects directly to the **Fivetran MCP Server** (`fivetran-mcp`) via stdio. The agent invokes `modify_connection` to rotate the credential, validates the update, and triggers a new sync run to verify the pipeline is healed.

---

## 🛠️ Technology Stack
* **Orchestration**: [Google ADK Framework](https://github.com/googleapis/google-adk) (Agent, Toolset, StdioConnectionParams)
* **LLM Core**: Vertex AI / Gemini 2.5 Flash & Gemini 2.5 Flash Lite
* **Integration Interface**: Model Context Protocol (MCP)
* **API Framework**: FastAPI & Uvicorn (Python 3.11+)
* **Third-Party APIs**: Fivetran REST APIs, Slack WebClient & Block Kit UI

---

## 📁 Repository Structure
```text
pipeline-sentry/
├── agents/                      # Vertex AI prompts & standalone triage logic
│   └── triage_agent.py          # Gemini 2.5 Flash Lite prompt classifying error logs
├── sentry/                      # Multi-agent coordination system
│   ├── agent.py                 # Coordinator, Fivetran & Slack Expert agents
│   └── runner.py                # Session executor running native ASGI event loops
├── connectors/                  # API wrappers and notification bridges
│   ├── fivetran_client.py       # Direct REST API requests to Fivetran
│   └── cloud_notifier.py        # Slack integration (Block Kit, threads & direct messages)
├── mcp_configs/                 # Config declarations for MCP providers
├── manifests/                   # Deployment manifests (openapi.yaml, cloud_run.yaml)
├── main.py                      # FastAPI Webhook, Slack events router & diagnostic routes
├── utility.py                   # JSON state/incident helper utilities
└── requirements.txt             # Project dependencies (including fivetran-mcp @ git)
```

---

## 🚀 Setup & Installation

### Prerequisites
* Python 3.11 or higher
* A GCP Project with the **Vertex AI API** enabled
* A Slack App with bot token (`xoxb-` permissions: `chat:write`, `commands`, `im:history`, `message.im`) and a signing secret/webhook URL configured.
* Fivetran Account API Credentials (API Key & Secret)

### 1. Clone & Install
```bash
git clone https://github.com/yashnagar67/Pipeline_Sentry.git
cd pipeline-sentry
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Create a `.env` file in the root directory:
```env
# Fivetran Credentials
FIVETRAN_API_KEY="your-fivetran-key"
FIVETRAN_API_SECRET="your-fivetran-secret"

# GCP Settings
GOOGLE_CLOUD_PROJECT="your-gcp-project-id"
GOOGLE_CLOUD_LOCATION="us-central1"
GOOGLE_APPLICATION_CREDENTIALS="/absolute/path/to/gcp-service-account-key.json"

# Slack API Details
SLACK_BOT_TOKEN="xoxb-your-slack-bot-token"
SLACK_WEBHOOK_URL="https://hooks.slack.com/services/..."
```

### 3. Run Locally
Expose your local port `8001` using `ngrok` (or a similar tool):
```bash
ngrok http 8001
```
Configure your Fivetran Webhook and Slack Event Subscription URL to point to your ngrok forwarding URL (e.g., `https://your-ngrok.ngrok-free.app/webhook/fivetran/` and `/slack/events`).

Start the local development server:
```bash
uvicorn main:app --reload --port 8001
```

### 4. Deploy to Google Cloud Run
Compile and deploy your containerized Sentry directly to Google Cloud Run:
```bash
gcloud run deploy pipeline-sentry \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --no-cpu-throttling \
  --project your-gcp-project-id
```
> [!IMPORTANT]
> The `--no-cpu-throttling` flag is required. This ensures Cloud Run allocates sufficient CPU to the background thread during MCP handshakes and agent execution, preventing timeout/session failures.

---

## 🧪 How to Run the Demo

1. **Initialize Session**: Open your Slack workspace and navigate to the App Home of your newly installed app. You will receive a visual guide card along with a **Valid Repair Token** (``).
2. **Break Pipeline**: Enter the Slack `/break-pipeline` command. This executes a manual sabotage script:
   - Updates Fivetran credentials for the target connector (`activate_ducky`) to an invalid token.
   - Triggers an instant force-sync run to push the connector into a `broken` state.
3. **Receive Triage Report**: The pipeline outage triggers Fivetran's webhook. The Sentry immediately replies with a Slack thread warning outlining the root cause.
4. **Authorize Remediation**: Reply directly in the Slack alert thread with the valid token:
   > "kjnfnowmf,nldghdgkhgklg"
5. **Watch it Heal**: Sentry parses the token, spawns the coordinator, connects to the MCP toolset, applies the fresh credentials via `modify_connection`, and automatically kicks off a sync run. The agent will respond in-thread to confirm the pipeline has successfully resumed operation.
