# Use official Python runtime as a parent image
FROM python:3.11-slim

# Install system dependencies including Tesseract for OCR and postgres deps
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    tesseract-ocr-eng \
    libpq-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Set the working directory in the container
WORKDIR /app

# Copy requirements and install
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# Copy the current directory contents into the container at /app
COPY . /app/

# Make wait-for-it.sh executable
RUN chmod +x /app/wait-for-it.sh

# Make port 5000 available to the world outside this container
EXPOSE 5000

# Run gunicorn server
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "3", "run:app"]
