# ==============================================================================
# Phase 3: Dockerized Reviewer
# Highly secure, sandboxed container for independent PR review and test execution
# ==============================================================================

FROM python:3.11-slim

# Prevent root execution
RUN useradd -ms /bin/bash reviewer_user

# Install Git and Pytest dependencies
RUN apt-get update && apt-get install -y git jq curl && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install security and testing frameworks
COPY requirements.txt ./
RUN pip install --no-cache-dir pytest flake8 bandit pytest-cov opentraces.ai

# Drop privileges
USER reviewer_user

# Copy Reviewer Agent Code
COPY src/reviewer_agent.py /app/reviewer_agent.py

# Strict entrypoint enforcing no external network beyond local git host
ENTRYPOINT ["python", "/app/reviewer_agent.py"]
