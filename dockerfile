# 1. Base Image: Use a lightweight Python version
FROM python:3.10-slim

# 2. Set Environment Variables
# Prevents Python from writing .pyc files
ENV PYTHONDONTWRITEBYTECODE=1 
# Keeps Python from buffering stdout/stderr (so you see logs immediately)
ENV PYTHONUNBUFFERED=1 

# 3. Set Working Directory
WORKDIR /app

# 4. Install Dependencies
# We copy just the requirements first to leverage Docker cache
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy Source Code
COPY src/ /app/

# 6. Command to run the application
CMD ["python", "main.py"]