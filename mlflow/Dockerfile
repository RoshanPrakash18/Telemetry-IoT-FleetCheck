FROM python:3.11-alpine3.19

RUN apk add --no-cache \
    build-base \
    postgresql-dev \
    musl-dev \
    python3-dev \
    libffi-dev \
    openssl-dev

RUN pip install --no-cache-dir mlflow psycopg2-binary

EXPOSE 5000

CMD ["mlflow", "server", "--host", "0.0.0.0", "--port", "5000"]
