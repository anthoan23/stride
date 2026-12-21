# Imagen runtime: pip instala las versiones exactas exportadas de uv.lock.
FROM python:3.12-slim

WORKDIR /app

# Capa de dependencias: solo se reconstruye si cambia requirements.txt.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY wsgi.py ./

EXPOSE 8000

# `app` es la instancia de wsgi.py.
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "wsgi:app"]
