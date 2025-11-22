# Use official Python runtime as a parent image
FROM python:3.9-slim

# Set working directory
WORKDIR /app

# Install system dependencies if needed
# RUN apt-get update && apt-get install -y ...

# Copy requirements first for caching
COPY cve-auto-analyzer/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the backend code
COPY cve-auto-analyzer/backend ./backend
COPY cve-auto-analyzer/ref ./ref

# Expose port
EXPOSE 8000

# Run the application
# Note: We run from /app, so module is backend.app
CMD ["uvicorn", "backend.app:app", "--host", "0.0.0.0", "--port", "8000"]
