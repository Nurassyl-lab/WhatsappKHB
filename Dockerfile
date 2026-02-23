# Use a lightweight Python image
FROM python:3.9

# Set the working directory
WORKDIR /app

# Install dependencies and create a virtual environment
RUN python3 -m venv /venv

# Set environment variable to use the virtual environment
ENV PATH="/venv/bin:$PATH"

# Copy the requirements.txt and install dependencies
COPY requirements.txt .
RUN pip install --upgrade pi
RUN pip install --upgrade pip
RUN pip install --no-cache-dir -r requirements.txt

# Copy only app.py (not the entire directory)
COPY app.py .

# Copy the .env file
COPY .env .env

# Copy the service account JSON file into the container
COPY ./whatappbot4accounting-ce1a980b3612.json /app/whatappbot4accounting-ce1a980b3612.json

# Expose the port FastAPI runs on
EXPOSE 8080

# Set the environment variable for Google credentials
ENV GOOGLE_APPLICATION_CREDENTIALS="/app/whatsappbot4accounting-ce1a980b3612.json"

# Run the FastAPI server
# CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8080"]
CMD ["sh", "-c", "uvicorn app:app --host 0.0.0.0 --port ${PORT:-8080}"]

