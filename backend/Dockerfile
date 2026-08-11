FROM python:3.13-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Sin compiladores: las dependencias `psycopg[binary]`, `bcrypt` y `cryptography`
# instalan wheels binarios precompilados, por lo que no se requieren
# build-essential/libpq-dev/gcc. Esto reduce el tamaño de la imagen y evita
# depender de la red de repos apt durante el build.

COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
