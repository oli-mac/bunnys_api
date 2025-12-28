FROM python:3.10-slim

# Install system dependencies
# libreoffice: for office document conversion
# poppler-utils: for pdf2image
# default-jre: often needed for some libreoffice functions
# build-essential: for compiling some python packages if needed
RUN apt-get update && apt-get install -y \
    libreoffice \
    poppler-utils \
    default-jre \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create a directory for temporary files if needed, though usually /tmp is used
RUN mkdir -p /app/temp

# Expose port (FastAPI default is 8000)
EXPOSE 8000

# Command to run the application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
