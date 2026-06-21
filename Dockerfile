# ---- stage 1: build the frontend ------------------------------------------
FROM node:22-slim AS frontend
WORKDIR /build
COPY frontend/package.json frontend/package-lock.json* ./
RUN npm install
COPY frontend/ ./
# same-origin /api in prod, so no VITE_API_BASE needed
RUN npm run build

# ---- stage 2: python backend serving the built SPA ------------------------
FROM python:3.13-slim AS app
WORKDIR /app

# uv for fast, reproducible installs
RUN pip install --no-cache-dir uv

# install backend deps first (better layer caching)
COPY backend/pyproject.toml /app/backend/pyproject.toml
RUN cd /app/backend && uv pip install --system -e .

# app code + committed seed data
COPY backend/ /app/backend/
# built frontend where main.py expects it (../frontend/dist relative to backend)
COPY --from=frontend /build/dist /app/frontend/dist

WORKDIR /app/backend
EXPOSE 8000
ENV ENABLE_SCHEDULER=false
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
