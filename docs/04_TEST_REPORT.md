# Test ve Kalite Güvencesi Raporu — Başvurum

> Sorumlu: Hüseyin · Sayılar 28 Aralık 2026 tarihli `main` dalına (`91a5920`) aittir.

## Test Stratejisi
Kuralların çoğunu hızlı birim ve API testleriyle, katmanların birlikte çalıştığını ise az sayıda entegrasyon testiyle doğruluyoruz.

| Katman | Yer | Neyi doğrular | Veritabanı |
|---|---|---|---|
| Birim ve API testleri | `tests/unit/` | İş kuralları, uç noktaların başarılı ve hatalı (4xx/5xx) yanıtları | Çoğunlukla bellek içi SQLite; şema, migration ve kullanıcı deposu testleri CI'da PostgreSQL |
| Entegrasyon testleri | `tests/integration/` | HTTP isteğinden veritabanına uçtan uca API akışları; tablolar Alembic migration'larıyla kurulur | Yalnızca gerçek PostgreSQL |
| Repo yapısı testleri | `tests/test_repo_structure.py` | Teslim için zorunlu dosyalar, başlıklar ve `SUBMISSION.json` alanları | Yok |

Öncelik verdiğimiz riskler:

- **Durum makinesi:** İzinli geçişler `200` döner. İzinsiz geçişler (ör. Ret → Mülakat) `422` döner ve kayıt değişmez.
- **Yetki:** Token yoksa, bozuksa veya süresi dolmuşsa `401` döner. Başkasının başvurusu, var olmayan başvuruyla aynı `404` yanıtını alır; böylece kaydın varlığı sızmaz.
- **LLM hataları:** Bozuk JSON, şemaya uymayan yanıt, zaman aşımı ve sağlayıcı hataları denenir. Hatalı yanıtın veritabanına yazılmadığı kontrol edilir.
- **Uyum skoru:** Zorunlu yetenek ağırlığı, eş anlamlı yazımlar ve yetenek içermeyen ilan gibi sınır durumları denenir.
- **Eşzamanlılık:** Aynı e-postayla aynı anda gelen dört kayıttan yalnızca biri başarılı olur, diğerleri `409` alır.
- **Güvenlik:** Şifreler hash'lenerek saklanır, şifre ve token loglara yazılmaz, istek sınırı aşılınca `429` döner.

**Testler gerçek LLM'e çıkmaz.** LLM istemcisi sahtesiyle değiştirilir. Ayrıca `tests/conftest.py`, gerçek ağa çıkmaya çalışan `httpx` isteklerinde testi başarısız sayar.

## Çalıştırma Komutları
Python 3.11 ile, repo kök klasöründe:

```bash
pip install -r requirements.txt -r requirements-dev.txt

ruff check .          # kod stili
pytest                # tüm testler; PostgreSQL verilmezse entegrasyon testleri atlanır
pytest tests/unit     # yalnızca birim ve API testleri
```

Entegrasyon testleri ve coverage için **boş ve yalnızca teste ayrılmış** bir PostgreSQL veritabanı gerekir; testler tabloları oluşturup siler:

```bash
# Linux / macOS / Git Bash
export TEST_DATABASE_URL=postgresql://kullanici:sifre@localhost:5432/stageup_test
pytest --cov --cov-report=term-missing
```

```powershell
# Windows PowerShell
$env:TEST_DATABASE_URL = "postgresql://kullanici:sifre@localhost:5432/stageup_test"
pytest --cov --cov-report=term-missing
```

Coverage'ı PostgreSQL ile ölçün; `%90` sınırı bu koşuya göre belirlenmiştir. CI her PR'da ve `main`'e her birleştirmede aynı komutu PostgreSQL 16 ile çalıştırır.

## Test Sonuçları
CI koşusu: [CI/CD #52335256765](https://github.com/ERDMRT/StageUp/actions/runs/52335256765) (`main`, `91a5920`)

| Ölçüm | Sonuç |
|---|---|
| Toplam test | 471 |
| Geçen | 470 |
| Başarısız | 0 |
| Atlanan | 1 |
| Coverage (satır + dal) | %99,39 (alt sınır %90) |
| Test süresi | yaklaşık 65 saniye |
| Ruff, Docker build, gizli anahtar taraması | Başarılı |

Atlanan test, durum geçmişi akışıdır. `GET /api/applications/{id}/history` ucu (K3-04, #16) `main`'e girince kendiliğinden çalışır.

Parametreli testlerde her girdi ayrı test sayılır. Dağılım:

| Alan | Test sayısı |
|---|---|
| Kimlik doğrulama ve güvenlik (kayıt, giriş, JWT, CORS, istek sınırı) | 111 |
| İlan analizi, LLM ve uyum skoru | 103 |
| Başvuru CRUD ve durum makinesi | 96 |
| Altyapı (ayarlar, hata yakalama, loglama, `/health`, arayüzün sunulması) | 62 |
| Veritabanı modelleri ve migration'lar | 39 |
| Yetenek profili | 32 |
| Repo yapısı | 22 |
| Entegrasyon akışları | 6 |
| **Toplam** | **471** |

## Bilinen Kısıtlar
- **Arayüz testleri bu sayılara dahil değildir.** Arayüz kodu ve Playwright uçtan uca testi (K5-02 – K5-05) bu ölçüm sırasında `main`'de yoktu.
- **LLM'in yanıt kalitesi otomatik ölçülmez.** Testler sahte yanıt kullanır; gerçek modelin bir ilanı ne kadar doğru çözümlediğini göstermez.
- **API testlerinin çoğu CI'da da SQLite kullanır.** PostgreSQL'e özgü davranışları entegrasyon, şema ve migration testleri kapsar.
- **Entegrasyon testleri yerelde PostgreSQL olmadan atlanır.** CI'da ise veritabanı yoksa atlanmaz, başarısız olur.
- **Yük testi yoktur.** Çok sayıda eşzamanlı kullanıcıyla performans ölçülmedi.
- **İstek sınırı tek süreç için test edilir.** Sayaçlar bellekte tutulur; birden fazla sunucuya geçilirse ortak bir depo ve yeni testler gerekir.
