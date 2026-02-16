# Dockerfile para GitHub Copilot Metrics Collector
# Build: docker build -t copilot-metrics .
# Run: docker run --env GITHUB_TOKEN=xxx --env GITHUB_ORG=xxx -v $(pwd):/app copilot-metrics

FROM python:3.11-slim

WORKDIR /app

# Instalar dependencias del sistema
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copiar archivos de requisitos
COPY requirements.txt .

# Instalar dependencias de Python
RUN pip install --no-cache-dir -r requirements.txt

# Copiar script principal
COPY copilot_metrics.py .

# Crear directorio para logs y outputs
RUN mkdir -p /app/output

# Healthcheck (opcional)
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import sys; sys.exit(0)"

# Ejecutar script
CMD ["python", "copilot_metrics.py"]
