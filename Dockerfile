# Build stage for Rhubarb
FROM debian:bookworm-slim AS rhubarb-builder

RUN apt-get update && apt-get install -y --no-install-recommends \
    wget \
    unzip \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Download and extract Rhubarb Lip Sync (Linux version)
RUN wget -q https://github.com/DanielSWolf/rhubarb-lip-sync/releases/download/v1.13.0/Rhubarb-Lip-Sync-1.13.0-Linux.zip \
    -O /tmp/rhubarb.zip \
    && unzip /tmp/rhubarb.zip -d /tmp/rhubarb \
    && mv /tmp/rhubarb/Rhubarb-Lip-Sync-1.13.0-Linux /opt/rhubarb \
    && chmod +x /opt/rhubarb/rhubarb \
    && rm /tmp/rhubarb.zip

# Production stage
FROM python:3.12-slim-bookworm

WORKDIR /app

# Install runtime dependencies for Rhubarb
RUN apt-get update && apt-get install -y --no-install-recommends \
    libstdc++6 \
    && rm -rf /var/lib/apt/lists/*

# Copy Rhubarb from builder stage
COPY --from=rhubarb-builder /opt/rhubarb /opt/rhubarb
ENV PATH="/opt/rhubarb:${PATH}"

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create temp directory for audio files
RUN mkdir -p /app/temp

# Expose port
EXPOSE 8080

# Run the application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
