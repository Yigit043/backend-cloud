# Backend server 2 (Mini Project 4): Django + Pillow, served by gunicorn on port 8000.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
EXPOSE 8000

# --access-logfile - writes every request to stdout, so "docker logs" shows it.
CMD ["gunicorn", "cloudsite.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "2", "--access-logfile", "-"]
