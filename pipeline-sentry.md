# Pipeline Sentry 🛡️
## Autonomous, Self-Healing Data Pipelines
*Google Cloud Agent Builder Hackathon Project Overview*

---

## 1. The Core Concept (Video Part 1: Intro & Value Prop)

### 🚨 The Problem: Alert Fatigue
* Data engineers managing data pipelines (like Fivetran) are routinely woken up in the middle of the night by automated alerts.
* Trivial issues—such as expired personal access tokens (PATs), rotating API keys, or simple credentials drift—require manual, late-night remediation.
* This results in downtime, alert fatigue, and broken business intelligence dashboards.

### 🤖 The Solution: Pipeline Sentry
* **Pipeline Sentry** acts as an autonomous on-call AI DevOps engineer.
* It intercepts failure alerts, diagnoses the root cause, requests human authorization in Slack, and automatically rotates credentials to heal the broken pipeline.
* Built using the **Google ADK (Agent Development Kit)** and the **Model Context Protocol (MCP)**, it closes the loop between alerting, reasoning, and automated repair.

---

## 2. System Workflow Diagram (The Phenomina Explained)

Below is the conceptual flow of the Pipeline Sentry architecture, designed to show how different systems communicate:

```text
[ Fivetran Sync Fail ] ──> (FastAPI Webhook Listener)
                                   │
                                   ├── [Immediate 200 OK Response] ──> (Prevents retries)
                                   ▼
                       (Triage Brain: Gemini 2.5 Flash Lite)
                                   │
                                   ├── [Diagnoses Root Cause]
                                   ▼
                       (Slack Alert Dispatcher) ──> [Interactive Block Kit Card]
                                                              │
                                                  [Human inputs valid PAT]
                                                              ▼
                       (Sentry Coordinator Agent: Gemini 2.5 Flash)
                                   │
                                   ├── [Validates Token & Delegates]
                                   ▼
                       (Fivetran Expert Sub-Agent)
                                   │
                        [Connects via Stdio]
                                   ▼
                       (Fivetran MCP Server) ──> [Executes 'modify_connection']
                                   │
                                   └── [Executes 'sync_connection']
                                   ▼
                       (Pipeline Healed & Resynced) ──> [Slack Thread Reply Success]
```

---

## 3. Technology Stack Breakdown (What We Used)
* **Google ADK (Agent Development Kit)**: Orchestrates the multi-agent hierarchy (Coordinator Agent and Fivetran Expert Sub-agent) and manages conversation memory sessions.
* **Vertex AI (Gemini 2.5 Flash & Flash Lite)**: Drives the reasoning engine, triaging raw logs instantly and determining necessary tool parameters.
* **Model Context Protocol (MCP)**: Bridges the LLM agents to Fivetran's REST APIs using the `fivetran-mcp` stdio server, enabling secure read/write tool execution.
* **FastAPI & Uvicorn**: Lightweight web core that handles async webhook execution, in-memory deduplication, and Slack Event notifications.
* **Slack Webhook & Block Kit**: Renders the developer mobile interface for interactive approvals and thread replies.

---

## 4. 1-Minute Video Audio Script Outline (For NotebookLM Voice Generation)

### **[0:00 - 0:15] - The Hook & The Problem**
* **Visual**: Scene of a tired data engineer waking up to a flashing red alert on their phone at 3 AM.
* **Voiceover**: *"Meet Dinesh. He’s a data engineer, and like thousands of others, he suffers from midnight alert fatigue. When a data pipeline breaks due to an expired token, Dinesh has to wake up, open his laptop, and rotate the credential manually. Why are humans doing a machine's job?"*

### **[0:15 - 0:35] - The Solution (Pipeline Sentry)**
* **Visual**: Animation showing the Pipeline Sentry logo shielding a network of data pipelines.
* **Voiceover**: *"Introducing Pipeline Sentry, an autonomous self-healing first responder for your data infrastructure. Built on Google Cloud Run with the Google ADK and Vertex AI, Pipeline Sentry intercepts webhook failure events, uses Gemini to diagnose the logs, and coordinates a fix."*

### **[0:35 - 0:50] - How it Works (Slack & MCP)**
* **Visual**: Diagram showing the Slack thread and the robot plumbing the connection.
* **Voiceover**: *"Instead of waking you up, the Sentry alerts your team in Slack with a clean triage report. Simply reply to the thread with your new token. The Sentry Coordinator uses the Model Context Protocol to securely modify the Fivetran connection, restart the sync, and verify the pipeline is healed."*

### **[0:50 - 1:00] - The Outro**
* **Visual**: Peaceful screen showing a green pipeline checkmark and Dinesh sleeping soundly.
* **Voiceover**: *"Minimal downtime, maximum control, and uninterrupted sleep. That’s autonomous operations. That’s Pipeline Sentry."*
