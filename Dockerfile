# Başvurum — tek imaj (backend + derlenmiş frontend)
# Faz 0'da Erdem tarafından tamamlanacak.
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
# Açılışta önce migration çalışır, sonra uvicorn başlar (K1-03).
CMD ["sh", "scripts/start.sh"]
