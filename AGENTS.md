# Yapay Zeka Kodlama Asistanı Kuralları — StageUp

## Proje Bağlamı
StageUp; staj/iş başvurularını kanban panosunda takip eden ve LLM ile ilan analizi yapan bir web uygulamasıdır. Backend: Python 3.11 + FastAPI + SQLAlchemy 2 + Alembic + PostgreSQL. Frontend: React + Vite + TypeScript + Material UI.

## Klasör Düzeni
- Tüm kaynak kodlar `src/` altındadır: `src/backend/` ve `src/frontend/`.
- Backend katmanları: `api/` (router'lar) → `services/` (iş mantığı) → `repositories/` (DB erişimi) → `models/` (SQLAlchemy). Router içinde doğrudan DB sorgusu yazma.
- Ortak parçalar: `core/` (ayarlar, veritabanı, güvenlik, metin karşılaştırma), `schemas/` (Pydantic), `prompts/` (LLM prompt'ları), `migrations/` (Alembic).
- `/health` dışındaki tüm uç noktalar `/api` altındadır ve `api/router.py` içinde toplanır.
- Frontend: `pages/` (sayfalar), `components/` (parçalar), `api/` (backend istekleri), `auth/` (oturum), `theme/`. Bileşen içinde doğrudan `fetch` yazma; istekler `api/client.ts` üzerinden gider.
- Backend ve uçtan uca testler `tests/` altındadır: `tests/unit/`, `tests/integration/`, `tests/e2e/`. Arayüz bileşen testleri (Vitest) `src/frontend/src/__tests__/` altındadır.

## Zorunlu Kurallar
1. Her yeni endpoint veya iş kuralı için `tests/`, her yeni ekran veya arayüz davranışı için `src/frontend/src/__tests__/` altında en az bir test yaz. Hata durumlarını (4xx) da test et.
2. Gizli anahtarlar (LLM API anahtarı, DB şifresi, JWT secret) asla koda gömülmez; `.env` üzerinden okunur ve `.env.example`'a sahte değerle eklenir.
3. Testlerde gerçek LLM API'si çağrılmaz; LLM istemcisi mock'lanır (`tests/conftest.py` içindeki `fake_gemini`).
4. Başvuru durum geçişleri yalnızca `services/` içindeki durum makinesi üzerinden yapılır; geçersiz geçiş `422` döner.
5. Kullanıcı yalnızca kendi kayıtlarına erişebilir; başkasının kaydı için `404` döner.
6. LLM çıktısı her zaman Pydantic şemasıyla doğrulanır; doğrulanmamış veri veritabanına yazılmaz.
7. Kod değişikliğinden sonra şunları çalıştır: `ruff check . && pytest` (backend), `npm run lint && npm run test && npm run build` (`src/frontend/` içinde).
8. Commit mesajları kısa ve Türkçe olsun: `feat: ...`, `fix: ...`, `test: ...`, `docs: ...`.
9. Emin olmadığın bir kütüphane fonksiyonunu uydurma; sürümünü `requirements.txt` / `package.json`'dan kontrol et.
10. İlan metni, ham LLM yanıtı, şifre ve token loglanmaz; hata yanıtlarına iç ayrıntı yazılmaz.
11. Yetenek adları `core/text.py` içindeki `fold_text` ile karşılaştırılır; tek başına `lower()` veya `casefold()` Türkçe İ/ı için yetmez.
12. Model değişikliği her zaman bir Alembic migration'ı ile birlikte gelir.
13. Uç nokta veya tablo değiştiren PR, `docs/02_ARCHITECTURE.md` dosyasını da günceller.
