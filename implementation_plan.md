# Hackathon Deployment Plan: Pipeline Sentry to Google Cloud Run

This plan guides you through deploying the **Pipeline Sentry** application to **Google Cloud Run** for hackathon testing. We prioritize speed and ease, keeping configuration simple.

---

## User Review Required

> [!WARNING]
> **Ephemeral Filesystem (Cloud Run Statelessness):**
> The current code reads and writes to local files `active_incidents.json` and `Workspace_token.json`. When Cloud Run scales down or restarts, any registered Slack tokens or active incident logs will be lost. 
> * **For the Hackathon Demo:** This is acceptable as long as you perform the Slack OAuth install and run the test soon after deployment.
> * **For Production:** These files should eventually be backed by Firestore or Cloud SQL.
>
> Please confirm if you are okay with keeping the local JSON file storage for this quick hackathon test.

> [!IMPORTANT]
> **MCP Tooling Dependency on `uvx` & `git`:**
> `sentry/agent.py` spawns the Fivetran MCP toolset using `uvx` and fetches it via `git+https://github.com/fivetran/fivetran-mcp`. Therefore, our Cloud Run container **must** have:
> 1. `git` installed (for cloning the repo).
> 2. `uv` installed (to run `uvx`).
> 
> We will configure this inside the custom `Dockerfile`.

---

## Proposed Changes

We will create a standard Dockerfile to package the application and update `requirements.txt` to include all required packages.

### Dependencies

#### [MODIFY] [requirements.txt](file:///d:/hkthon/pipeline-sentry/requirements.txt)
Update `requirements.txt` to include missing framework libraries like `google-adk`, `python-dotenv`, `slack-sdk`, and `httpx` to ensure the container build does not fail.

```text
google-genai
google-adk
mcp
requests
httpx
fastapi
uvicorn
python-dotenv
slack-sdk
```

---

### Dockerfile

#### [NEW] [Dockerfile](file:///d:/hkthon/pipeline-sentry/Dockerfile)
Create a `Dockerfile` in the root of the project to build the Python environment, install `uv`, `git`, and all standard dependencies, and run the FastAPI server.

```dockerfile
# Use a lightweight python image
FROM python:3.11-slim

# Install system dependencies (git is required by uvx to pull git+https repos)
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    && rm -rf /var/lib/apt/lists/*

# Install uv (which provides uvx)
RUN pip install --no-cache-dir uv

# Set environment variables
ENV PYTHONUNBUFFERED=True
ENV PORT=8080

# Create application directory
WORKDIR /app

# Copy dependency file and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY . .

# Expose port 8080 and start FastAPI with Uvicorn
CMD exec uvicorn main:app --host 0.0.0.0 --port ${PORT}
```

---

## Verification Plan

### Manual Verification
1. **Build and Deploy to Cloud Run:**
   Execute `gcloud run deploy` command to spin up the container.
2. **Test public endpoints:**
   Visit the generated URL in the browser (e.g. `https://<service-url>/`) to ensure it responds with `{"message": "Welcome to Pipeline Sentry"}`.
3. **Verify webhooks:**
   Update the Fivetran and Slack developer portals with the live Cloud Run URL.
4. **Trigger remediation:**
   Send `/break-pipeline` in Slack and observe the agent diagnosing and self-healing.
