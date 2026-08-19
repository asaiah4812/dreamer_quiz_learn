FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    tesseract-ocr \
    poppler-utils \
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements/base.txt /app/requirements/base.txt
COPY backend/requirements/production.txt /app/requirements/production.txt

RUN pip install --no-cache-dir -r /app/requirements/production.txt

COPY backend/ /app/

EXPOSE 8000
