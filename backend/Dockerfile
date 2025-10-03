FROM python:3.10-slim

# Set working directory
WORKDIR /app

# Copy source code
COPY . /app

# Install dependencies
RUN pip install --upgrade pip
RUN pip install -r requirements.txt

# Expose API port
EXPOSE 8000

# Run API (giả sử bạn dùng uvicorn với FastAPI)
CMD ["python", "api_chatbot1.py"]
