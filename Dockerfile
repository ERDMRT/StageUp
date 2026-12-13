# Başvurum — tek imaj (backend + derlenmiş frontend)
# Faz 0'da Erdem tarafından tamamlanacak.
FROM python:3.11-slim
WORKDIR /app
COPY . .
# RUN pip install --no-cache-dir -r requirements.txt
# CMD ["uvicorn", "src.backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
