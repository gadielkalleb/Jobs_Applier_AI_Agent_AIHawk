# =============================================================================
# Stage 1: Builder — instala dependências Python
# =============================================================================
FROM python:3.11-slim AS builder

WORKDIR /app

# Instala dependências de build (apenas no stage de build)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copia e instala requirements em camadas separadas para melhor cache
COPY requirements.txt requirements.api.txt ./
RUN pip install --upgrade pip && \
    pip install --no-cache-dir --prefix=/install -r requirements.txt && \
    pip install --no-cache-dir --prefix=/install -r requirements.api.txt

# =============================================================================
# Stage 2: Runtime — imagem final de produção
# =============================================================================
FROM python:3.11-slim AS runtime

# Metadados da imagem
LABEL maintainer="AIHawk" \
      description="Jobs Applier AI Agent — FastAPI" \
      version="1.0"

# System deps para WeasyPrint (pango, cairo, gobject) e Chrome (automação)
# Instalados em um único RUN para minimizar layers e limpar cache na mesma camada
RUN apt-get update && apt-get install -y --no-install-recommends \
    # WeasyPrint system libraries
    libpango-1.0-0 \
    libpangoft2-1.0-0 \
    libpangocairo-1.0-0 \
    libcairo2 \
    libcairo-gobject2 \
    libgdk-pixbuf-2.0-0 \
    libffi-dev \
    shared-mime-info \
    libglib2.0-0 \
    libjpeg62-turbo \
    libopenjp2-7 \
    # Chrome/Chromium for Selenium automation
    chromium \
    chromium-driver \
    # Utilities
    curl \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# Copia os pacotes Python do stage builder
COPY --from=builder /install /usr/local

WORKDIR /app

# Cria usuário não-root para segurança (UID/GID explícitos)
RUN groupadd -g 1001 appgroup && \
    useradd -u 1001 -g appgroup -s /bin/sh -m appuser

# Copia o código da aplicação
COPY --chown=appuser:appgroup . .

# Garante que o diretório de logs existe
# Garante que os diretórios de logs existem e têm as permissões corretas
RUN mkdir -p apps/api/services/aihawk/libs/resume_and_cover_builder/logs \
    && mkdir -p log \
    && chown -R appuser:appgroup apps/ log/


# Variáveis de ambiente para produção
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/app \
    # Aponta o Chromium instalado via apt para o selenium/webdriver-manager
    CHROME_BIN=/usr/bin/chromium \
    CHROMEDRIVER_PATH=/usr/bin/chromedriver

USER appuser

EXPOSE 8000

# Health check da API
HEALTHCHECK --interval=30s --timeout=10s --start-period=15s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Entrypoint de produção — sem --reload
CMD ["uvicorn", "apps.api.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]
