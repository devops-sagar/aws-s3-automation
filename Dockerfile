# Base image
FROM python:3.13-slim

# Python runtime configuration
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Set application directory
WORKDIR /app

# Install application dependencies
COPY requirements.txt .

RUN python -m pip install --no-cache-dir -r requirements.txt

# Create a non-root application user
RUN useradd --create-home --uid 10001 appuser

# Copy application source code
COPY s3_manager.py settings.py ./

# Create application directories
RUN mkdir -p uploads downloads logs \
    && chown -R appuser:appuser /app

# Run application as non-root user
USER appuser

# Application entry point
ENTRYPOINT ["python", "s3_manager.py"]

# Default command
CMD ["--help"]