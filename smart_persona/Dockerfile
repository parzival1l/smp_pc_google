FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install PDM
RUN pip install -U pip setuptools wheel
RUN pip install pdm

# Copy project files
COPY pyproject.toml pdm.lock* ./
COPY src/ ./src/

# Install dependencies
RUN pdm install --prod --no-lock --no-editable

# Expose port
EXPOSE 8000

# Run the application
CMD ["pdm", "run", "uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
