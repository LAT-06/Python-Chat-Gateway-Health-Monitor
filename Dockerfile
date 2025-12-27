FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    netcat-openbsd \
    && rm -rf /var/lib/apt/lists/*

# Copy application files
COPY monitor.py /app/
COPY health_check.py /app/
COPY log_parser.py /app/
COPY config.yaml /app/
COPY requirements.tx[t] /app/

# Install Python dependencies
RUN pip install --no-cache-dir pyyaml

# Make scripts executable
RUN chmod +x /app/monitor.py

# Create volume mount point for logs
VOLUME ["/logs"]

# Set environment variables
ENV PYTHONUNBUFFERED=1

# Default command
CMD ["python", "monitor.py", "--help"]
