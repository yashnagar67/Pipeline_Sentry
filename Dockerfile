# Use a lightweight python image
FROM python:3.11-slim

# Install system dependencies (git is required by uvx to pull git+https repos)
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    && rm -rf /var/lib/apt/lists/*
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
