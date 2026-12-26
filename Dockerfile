# StageUp — tek imaj: derlenmiş arayüz + backend

# 1. aşama: arayüzü derler. Node yalnızca burada kullanılır, son imaja girmez.
FROM node:20-alpine AS frontend
WORKDIR /frontend
# "fronten[d]" deseni bilerek kullanıldı: src/frontend henüz yokken de derleme kırılmaz (K5-02).
COPY src/fronten[d]/package*.json ./
RUN if [ -f package.json ]; then npm ci; fi
COPY src/fronten[d] ./
RUN if [ -f package.json ]; then npm run build; else mkdir dist; fi

# 2. aşama: çalışan imaj.
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
COPY --from=frontend /frontend/dist src/frontend/dist
# Açılışta önce migration çalışır, sonra uvicorn başlar (K1-03).
CMD ["sh", "scripts/start.sh"]
