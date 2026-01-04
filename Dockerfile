# fastapi_service/Dockerfile

FROM python:3.10-slim

# 1. Install Dependencies
RUN apt-get update && apt-get install -y \
    && rm -rf /var/lib/apt/lists/*

# 2. Set working directory
WORKDIR /code

# 3. Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Copy the entire current directory (app, requirements, etc.) into /code
COPY . .

# 5. Expose port
EXPOSE 8000

# 6. Start Server
# Because we copied everything to /code, uvicorn finds 'app.main' at /code/app/main.py
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]