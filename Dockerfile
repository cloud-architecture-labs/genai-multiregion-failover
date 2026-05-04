# ==============================================================================
# VERTEX AI MULTI-REGION ROUTING ARCHITECTURE
# ==============================================================================
# Base Image: Lightweight, secure, and highly optimized for Python production.
FROM python:3.11-slim

# SECURITY & PERFORMANCE FLAGS:
# Prevent Python from writing .pyc cache files to the container disk.
# Force unbuffered output so application logs stream instantly to the console.
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# ==============================================================================
# SECURE WORKSPACE CONFIGURATION
# ==============================================================================
# Create a dedicated non-root system user. 
# Executing containers as root is a critical OWASP vulnerability.
RUN useradd --create-home --shell /bin/bash vertex_user

# Define the execution directory
WORKDIR /app

# ==============================================================================
# DEPENDENCY INJECTION
# ==============================================================================
# Copy only the requirements first to leverage Docker's layer caching mechanics
COPY requirements.txt .

# Upgrade pip and install the Google GenAI SDK without storing massive cache files
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# ==============================================================================
# PAYLOAD DEPLOYMENT
# ==============================================================================
# Inject both the Diagnostic Matrix and the Production scripts into the container
COPY multiregion-diagnostic.py .
COPY gemini-us-router.py .

# Transfer directory ownership to the secure non-root user
RUN chown -R vertex_user:vertex_user /app

# Drop root privileges immediately
USER vertex_user

# ==============================================================================
# EXECUTION PROTOCOL
# ==============================================================================
# Toggle the active CMD line below to select which script the container executes upon boot.

# Option A: Execute the 24-Test Exhaustive Diagnostic Matrix
CMD ["python", "multiregion-diagnostic.py"]

# Option B: Execute the Production Routing Implementation
# CMD ["python", "gemini-us-router.py"]