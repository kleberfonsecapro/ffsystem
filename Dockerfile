FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HOME=/tmp

RUN groupadd --system ffsystem && useradd --system --gid ffsystem --no-create-home --home-dir /app ffsystem

RUN apt-get update && \
    apt-get install -y --no-install-recommends libpq-dev gcc postgresql-client python3-dev libpango-1.0-0 libpangocairo-1.0-0 libgdk-pixbuf-2.0-0 libffi-dev libcairo2 curl && \
    rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p /app/media && \
    SECRET_KEY=dummy-build-only python manage.py collectstatic --noinput && \
    chown -R ffsystem:ffsystem /app

USER ffsystem

EXPOSE 8000

ENTRYPOINT ["/app/entrypoint.sh"]
