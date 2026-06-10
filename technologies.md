# Technologies Used 🛠️

Here is a comprehensive breakdown of the languages, frameworks, platforms, databases, APIs, and tools used to build **Pipeline Sentry**:

---

## 💻 Languages
* **Python (3.11+)**: The core language used to implement the agent orchestration, web endpoints, and API connectors.

---

## 🤖 Agentic Frameworks & AI
* **Google ADK (Agent Development Kit)**: The foundation of our multi-agent architecture. It manages state, routes tasks between the **Coordinator** and specialized sub-agents, and handles tool contexts.
* **Model Context Protocol (MCP)**: Used to connect the agents securely to third-party tools. We utilize `StdioConnectionParams` to communicate with the MCP servers directly using stdout/stdin.
* **Google Vertex AI / Gemini**:
  * `gemini-2.5-flash`: Powering the **Sentry Coordinator** for high-level reasoning and task delegation.
  * `gemini-2.5-flash-lite`: Powering the **Triage Brain** for rapid classification of error logs and generation of structured triage summaries.

---

## 🌐 Web Frameworks & Servers
* **FastAPI**: Used as the primary ASGI web framework to handle high-throughput, low-latency webhook endpoints.
* **Uvicorn**: High-performance ASGI server for running the FastAPI web application.
* **HTTPX & Requests**: Used to execute asynchronous and synchronous HTTP operations across third-party APIs.

---

## ☁️ Cloud Services & Platforms
* **Google Cloud Run**: Used to host the containerized FastAPI backend. Configured with `--no-cpu-throttling` to guarantee continuous CPU resource allocation for active agent loops.
* **Docker**: Used to package and containerize the entire application, pre-compiling the `fivetran-mcp` package into the environment.

---

## 🗄️ Databases & State Persistence
* **JSON File Database (`active_incidents.json` & `Workspace_token.json`)**: Lightweight flat-file storage to persist and look up:
  * Incident status reports
  * Active Slack message thread IDs (mapping Slack threads to specific pipeline crashes)
  * Welcomed developers and current active workspace configuration keys.

---

## 🔌 APIs & Third-Party Integrations
* **Fivetran MCP Server (`fivetran-mcp`)**: An official MCP package that exposes Fivetran configuration schemas and endpoints (`modify_connection`, `sync_connection`, etc.) directly to LLM agents.
* **Fivetran REST API**: Used to query connector setup status, read error tasks, and force manual synchronizations.
* **Slack Web Client (`slack_sdk`)**: Handles Slack message dispatching, Block Kit visual cards rendering, and threading replies back to developers.
* **Slack Events & Slash Commands API**: Listens to developer thread replies and manual triage slash commands (`/break-pipeline`).

---

## 🛠️ Development & Tunneling Tools
* **ngrok**: Used to create secure tunnels from public HTTP endpoints to the local FastAPI port (`8001`), allowing live testing of Fivetran webhooks and Slack events on local development setups.
