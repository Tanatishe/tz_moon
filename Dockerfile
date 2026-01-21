FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN sed -i 's/\r$//' scripts/entrypoint.sh 2>/dev/null || true
RUN chmod +x scripts/entrypoint.sh

ENV PYTHONPATH=/app
ENV DATABASE_URL=postgresql+asyncpg://postgres:postgres@db:5432/organizations_db

EXPOSE 8000

ENTRYPOINT ["scripts/entrypoint.sh"]
