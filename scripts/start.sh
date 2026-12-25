#!/bin/sh
# Container giriş noktası: önce veritabanı şemasını son sürüme getirir, sonra uygulamayı başlatır.
# Migration başarısız olursa uygulama hiç açılmaz; eski şemayla istek kabul edilmez.
set -e

alembic upgrade head

# Render portu PORT değişkeniyle verir; yerelde 8000 kullanılır.
exec uvicorn src.backend.main:app --host 0.0.0.0 --port "${PORT:-8000}"
