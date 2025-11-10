FROM python:3.12-slim

# system deps for psycopg2
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 gcc python3-dev build-essential \
  && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .

CMD ["python", "app.py"]
