FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .

RUN apt-get update && apt-get install -y \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir --upgrade pip
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

RUN mkdir -p models

EXPOSE 8080

CMD ["gunicorn","-b","0.0.0.0:8080","-w","1","--timeout","120","app:app"]