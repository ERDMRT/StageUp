# Yapay Zeka Kodlama Asistanı Kuralları — Başvurum

## Proje Bağlamı
Başvurum; staj/iş başvurularını kanban panosunda takip eden ve LLM ile ilan analizi yapan bir web uygulamasıdır. Backend: Python 3.11 + FastAPI + SQLAlchemy 2 + Alembic + PostgreSQL. Frontend: React + Vite + TypeScript + Material UI.

## Klasör Düzeni
- Tüm kaynak kodlar `src/` altındadır: `src/backend/` ve `src/frontend/`.
- Backend katmanları: `api/` (router'lar) → `services/` (iş mantığı) → `repositories/` (DB erişimi) → `models/` (SQLAlchemy). Router içinde doğrudan DB sorgusu yazma.
- Tüm testler `tests/` altındadır: `tests/unit/`, `tests/integration/`, `tests/e2e/`.

## Zorunlu Kurallar
1. Her yeni endpoint veya iş kuralı için `tests/` altında en az bir test yaz. Hata durumlarını (4xx) da test et.
2. Gizli anahtarlar (LLM API anahtarı, DB şifresi, JWT secret) asla koda gömülmez; `.env` üzerinden okunur ve `.env.example`'a sahte değerle eklenir.
3. Testlerde gerçek LLM API'si çağrılmaz; LLM istemcisi mock'lanır.
4. Başvuru durum geçişleri yalnızca `services/` içindeki durum makinesi üzerinden yapılır; geçersiz geçiş `422` döner.
5. Kullanıcı yalnızca kendi kayıtlarına erişebilir; başkasının kaydı için `404` döner.
6. LLM çıktısı her zaman Pydantic şemasıyla doğrulanır; doğrulanmamış veri veritabanına yazılmaz.
7. Kod değişikliğinden sonra şunları çalıştır: `ruff check . && pytest` (backend), `npm run lint && npm run build` (frontend).
8. Commit mesajları kısa ve Türkçe olsun: `feat: ...`, `fix: ...`, `test: ...`, `docs: ...`.
9. Emin olmadığın bir kütüphane fonksiyonunu uydurma; sürümünü `requirements.txt` / `package.json`'dan kontrol et.
