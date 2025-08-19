# Use official TensorFlow image as base with platform specification
FROM --platform=linux/arm64 tensorflow/tensorflow:2.15.0

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better cache utilization
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir --ignore-installed blinker && \
    pip install --no-cache-dir -r requirements.txt --force-reinstall

# Copy the rest of the application
COPY . ./backend

# Set Python path
ENV PYTHONPATH=/app

# Expose port
EXPOSE 8000

# Run the application as a module
CMD ["python", "-m", "uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
