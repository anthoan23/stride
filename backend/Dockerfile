FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

COPY requirements.txt ./
# Torch CPU primero: la rueda de PyPI por defecto trae CUDA (varios GB
# que esta demo CPU-only no usa). Se extrae la versión fijada en
# requirements.txt y, como pip encuentra torch ya instalado con esa
# misma versión, el paso siguiente no lo vuelve a descargar.
RUN TORCH_PIN=$(grep -E '^torch==' requirements.txt | cut -d= -f3) \
 && pip install --no-cache-dir "torch==${TORCH_PIN}" \
      --index-url https://download.pytorch.org/whl/cpu \
 && pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY wsgi.py ./

# Cache de modelos (CLIP vía Hugging Face, BM25 vía fastembed). El
# compose monta aquí un volumen nombrado; Docker inicializa el volumen
# con el contenido y propietario de esta carpeta, por eso chown ANTES
# de USER: appuser debe poder escribir en él.
RUN useradd --create-home --uid 10001 appuser \
 && mkdir -p /app/.cache \
 && chown appuser:appuser /app/.cache
ENV XDG_CACHE_HOME=/app/.cache
USER appuser

EXPOSE 8000

CMD ["gunicorn", "wsgi:app", \
     "--worker-class", "gthread", \
     "--workers", "1", \
     "--threads", "8", \
     "--bind", "0.0.0.0:8000", \
     "--access-logfile", "-", \
     "--error-logfile", "-"]
