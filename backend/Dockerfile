FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /srv

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY app ./app
COPY scripts ./scripts

# Processus non privilégié
RUN useradd --system --uid 10001 --no-create-home appuser
USER appuser

EXPOSE 8000

# --proxy-headers : l'IP réelle vient de Caddy (nécessaire à la limitation de débit)
# --forwarded-allow-ips : l'API n'est joignable que depuis le réseau interne de Docker
CMD ["uvicorn", "app.main:app", \
     "--host", "0.0.0.0", "--port", "8000", \
     "--workers", "2", \
     "--proxy-headers", "--forwarded-allow-ips", "*"]
