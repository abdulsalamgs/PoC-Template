FROM python:3.12-slim

RUN pip install uv

WORKDIR /app

ENV UV_LINK_MODE=copy
ENV VIRTUAL_ENV=/app/.venv
ENV PATH="/app/.venv/bin:$PATH"

COPY pyproject.toml ./
RUN uv sync --no-install-project

COPY . .

RUN mkdir -p /app/data
RUN chmod +x /app/entrypoint.sh

EXPOSE 8000

ENTRYPOINT ["/app/entrypoint.sh"]
