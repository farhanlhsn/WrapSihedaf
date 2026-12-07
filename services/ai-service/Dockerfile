FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /srv

# Torch CPU (tanpa CUDA) supaya image kecil; model hanya ±12 ribu parameter.
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY sihedaf ./sihedaf
COPY app ./app

RUN useradd --system --uid 10001 ai && chown -R ai /srv
USER ai

EXPOSE 8001
HEALTHCHECK --interval=15s --timeout=5s --start-period=40s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8001/health', timeout=4).status == 200 else 1)"

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8001", "--workers", "2"]
