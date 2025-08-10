# Dockerfile
# Use an official Python runtime as a parent image
FROM python:3.9-slim

# Set the working directory in the container
WORKDIR /usr/src/app

# Set environment variables to prevent Python from writing .pyc files
# and to ensure output is sent straight to the terminal
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Copy the dependencies file
COPY requirements.txt .

# Install the dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application code into the container
COPY ./app /usr/src/app/app

# Expose the port the app runs on
EXPOSE 8000

# The command to run the application using a production-ready server
# This will be the main process for the container
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]