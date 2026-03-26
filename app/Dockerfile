FROM python:3.12-slim

ARG BUILD_DATE=unknown
ARG VCS_REF=unknown

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PATH="/opt/venv/bin:$PATH"

RUN groupadd --system app && useradd --system --gid app --create-home app
RUN python -m venv /opt/venv

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && pip install --no-cache-dir -r requirements.txt

COPY . .
RUN mkdir -p /var/log/devops-demo && chown -R app:app /app /var/log/devops-demo

LABEL org.opencontainers.image.title="sre-demo-storefront"
LABEL org.opencontainers.image.description="FastAPI workload used by the observability and SRE portfolio lab."
LABEL org.opencontainers.image.created="${BUILD_DATE}"
LABEL org.opencontainers.image.revision="${VCS_REF}"

USER app

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
