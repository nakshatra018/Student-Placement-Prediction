# Use official lightweight Python image
FROM python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PORT=5000
ENV HOST=0.0.0.0

# Set work directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy and install Python requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install --no-cache-dir waitress

# Copy project files
COPY . .

# Ensure standard model training file has been executed before building container
# (If models don't exist, we run it; else it uses the pre-trained models)
RUN if [ ! -f "models/random_forest_model.joblib" ]; then python train_model.py; fi

# Expose port
EXPOSE 5000

# Run production script
CMD ["python", "run_production.py"]
