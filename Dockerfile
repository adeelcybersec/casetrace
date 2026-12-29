# Build the screens first, then put them beside Django in one image.
FROM node:22-slim AS screens
WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim
WORKDIR /app/backend
COPY backend/requirements-app.txt ./
RUN pip install --no-cache-dir -r requirements-app.txt
COPY backend/ ./
COPY --from=screens /app/frontend/dist /app/frontend/dist
# The application does not run as root, so a break-in can do less.
RUN useradd --create-home casetrace && mkdir -p /data && chown casetrace /data
USER casetrace
ENV MEDIA_ROOT=/data/media SIGNING_KEY_FILE=/data/signing_key.pem
EXPOSE 8000
# A long timeout, because an upload may be 500 MB.
CMD ["gunicorn", "config.wsgi", "--bind", "0.0.0.0:8000", "--workers", "2", "--threads", "8", "--timeout", "300"]
