# Multi-stage build for Jarvis 2.0
FROM python:3.11-slim as python-base

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Create app directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy Python backend code
COPY backend/ ./backend/
COPY config/ ./config/
COPY scripts/ ./scripts/

# Install Node.js
FROM node:18-alpine as node-base

# Set working directory for frontend
WORKDIR /app/frontend

# Copy package files
COPY frontend/package*.json ./

# Install Node.js dependencies
RUN npm ci --only=production

# Copy frontend source code
COPY frontend/src/ ./src/
COPY frontend/public/ ./public/

# Build frontend
RUN npm run build

# Final stage
FROM python:3.11-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# Install runtime dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Create app directory
WORKDIR /app

# Copy Python dependencies from python-base
COPY --from=python-base /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=python-base /usr/local/bin /usr/local/bin

# Copy Python backend code
COPY --from=python-base /app/backend ./backend
COPY --from=python-base /app/config ./config
COPY --from=python-base /app/scripts ./scripts

# Copy built frontend from node-base
COPY --from=node-base /app/frontend/build ./frontend/build

# Create necessary directories
RUN mkdir -p data/logs data/conversations data/documents data/generated_files data/generated_images data/research_db data/security_output

# Create non-root user
RUN useradd --create-home --shell /bin/bash jarvis && \
    chown -R jarvis:jarvis /app

# Switch to non-root user
USER jarvis

# Expose ports
EXPOSE 8001 8002 8003 8004

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8001/health || exit 1

# Default command
CMD ["python", "backend/llm_server.py"]
