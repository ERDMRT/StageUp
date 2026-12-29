# Test ve Kalite Güvencesi Raporu — StageUp

> Sorumlu: Hüseyin · Sayılar 29 Aralık 2026 tarihli `main` dalına (`959aab9`) aittir.

## Test Stratejisi
Kuralların çoğunu hızlı birim ve API testleriyle, katmanların birlikte çalıştığını az sayıda entegrasyon testiyle doğruluyoruz. Arayüzü bileşen testleriyle, ana kullanıcı akışını ise gerçek tarayıcıda tek bir uçtan uca testle deniyoruz.

| Katman | Yer | Neyi doğrular | Veritabanı |
|---|---|---|---|
| Birim ve API testleri | `tests/unit/` | İş kuralları, uç noktaların başarılı ve hatalı (4xx/5xx) yanıtları | Çoğunlukla bellek içi SQLite; şema, migration ve kullanıcı deposu testleri CI'da PostgreSQL |
| Entegrasyon testleri | `tests/integration/` | HTTP isteğinden veritabanına uçtan uca API akışları; tablolar Alembic migration'larıyla kurulur | Yalnızca gerçek PostgreSQL |
| Arayüz birim testleri | `src/frontend/src/__tests__/` | Sayfalar, formlar, yönlendirme ve API istemcisi (Vitest + Testing Library, jsdom) | Yok; `fetch` sahtesiyle değiştirilir |
| Uçtan uca test | `tests/e2e/` | Derlenmiş arayüz ile gerçek backend'in tarayıcıda birlikte çalışması (Playwright, Chromium) | CI'da PostgreSQL, yerelde varsayılan olarak SQLite |
| Repo yapısı testleri | `tests/test_repo_structure.py` | Teslim için zorunlu dosyalar, başlıklar ve `SUBMISSION.json` alanları | Yok |

Öncelik verdiğimiz riskler:

- **Durum makinesi:** İzinli geçişler `200` döner. İzinsiz geçişler (ör. Ret → Mülakat) `422` döner ve kayıt değişmez.
- **Yetki:** Token yoksa, bozuksa veya süresi dolmuşsa `401` döner. Başkasının başvurusu, var olmayan başvuruyla aynı `404` yanıtını alır; böylece kaydın varlığı sızmaz.
- **LLM hataları:** Bozuk JSON, şemaya uymayan yanıt, zaman aşımı ve sağlayıcı hataları denenir. Hatalı yanıtın veritabanına yazılmadığı kontrol edilir.
- **Uyum skoru:** Zorunlu yetenek ağırlığı, eş anlamlı yazımlar ve yetenek içermeyen ilan gibi sınır durumları denenir.
- **Eşzamanlılık:** Aynı e-postayla aynı anda gelen dört kayıttan yalnızca biri başarılı olur, diğerleri `409` alır.
- **Güvenlik:** Şifreler hash'lenerek saklanır, şifre ve token loglara yazılmaz, istek sınırı aşılınca `429` döner.
- **İlan arama (Jooble):** Sağlayıcı hatasında `503` döner ve API anahtarı yanıta sızmaz. Güvensiz linkli ya da başlıksız ilanlar atlanır, istek sınırı kullanıcı başına uygulanır.
- **Arayüzde hata gösterimi:** Panoda `422` alan kart eski sütununa döner ve uyarı çıkar; aynı anda taşınan diğer kart etkilenmez. `401`, `409`, `429`, `500` ve `503` yanıtlarının kullanıcıya nasıl yansıdığı da denenir.

Uçtan uca test tek senaryoda şu adımları izler: kayıt → başvuru ekleme → kartı sürükleyerek Mülakat'a, sonra Ret'e taşıma → Ret → Mülakat denemesinde `422` uyarısı → yetenek ekleme → ilan analizi ve uyum skoru.

**Testler gerçek LLM'e çıkmaz.** LLM istemcisi sahtesiyle değiştirilir; uçtan uca testin sunucusu (`tests/e2e/run_e2e_server.py`) da sabit yanıt veren sahte istemci kullanır. Jooble'a da istek gitmez, yanıtları sahtedir. Ayrıca `tests/conftest.py`, gerçek ağa çıkmaya çalışan `httpx` isteklerinde testi başarısız sayar.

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

Arayüz testleri için Node 20 veya üstü gerekir; `src/frontend` klasöründe:

```bash
npm ci
npm run lint     # kod stili
npm run test     # birim testleri
npm run build    # tip denetimi ve derleme
```

Uçtan uca test derlenmiş arayüzü kullanır, bu yüzden önce `npm run build` çalıştırılmalıdır. İki terminal gerekir:

```bash
# 1. terminal, repo kök klasöründe: sahte LLM'li sunucu (http://127.0.0.1:8000)
python tests/e2e/run_e2e_server.py

# 2. terminal, src/frontend klasöründe
npx playwright install chromium    # yalnızca ilk seferde
npm run test:e2e
```

Sunucu, `DATABASE_URL` tanımlı değilse yerelde `e2e_test.db` adlı bir SQLite dosyası oluşturur. Test kayıt eklediği için `DATABASE_URL` canlı veritabanını göstermemelidir.

## Test Sonuçları
CI koşusu: [CI/CD #125](https://github.com/ERDMRT/StageUp/actions/runs/52578518873) (`main`, `959aab9`)

| Ölçüm | Backend | Arayüz birim | Uçtan uca |
|---|---|---|---|
| Toplam test | 553 | 78 | 1 |
| Geçen | 553 | 78 | 1 |
| Başarısız | 0 | 0 | 0 |
| Atlanan | 0 | 0 | 0 |
| Test süresi | 79 sn | 32 sn | 8,9 sn |

Backend coverage'ı (satır + dal) %99,46, alt sınır %90. Ruff, ESLint, arayüz derlemesi, Docker build ve gizli anahtar taraması da aynı koşuda başarılıdır.

Parametreli testlerde her girdi ayrı test sayılır. Backend testlerinin dağılımı:

| Alan | Test sayısı |
|---|---|
| Kimlik doğrulama ve güvenlik (kayıt, giriş, JWT, CORS, istek sınırı) | 111 |
| Başvuru CRUD, durum makinesi, durum geçmişi ve yaklaşan mülakatlar | 118 |
| İlan analizi, LLM ve uyum skoru | 103 |
| Altyapı (ayarlar, hata yakalama, loglama, `/health`, arayüzün sunulması) | 62 |
| Veritabanı modelleri ve migration'lar | 39 |
| Yetki (kayıtların yalnızca sahibine açık olması) | 37 |
| Yetenek profili | 32 |
| İlan arama (Jooble) | 23 |
| Repo yapısı | 22 |
| Entegrasyon akışları | 6 |
| **Toplam** | **553** |

Arayüz birim testlerinin dağılımı:

| Alan | Test sayısı |
|---|---|
| Kanban panosu | 8 |
| Başvuru formu, detay sayfası ve yaklaşan mülakatlar | 42 |
| Giriş, kayıt ve korumalı sayfalar | 8 |
| API istemcisi (token, hata mesajları) | 7 |
| İlan analizi ekranı | 6 |
| İlan arama ekranı | 7 |
| **Toplam** | **78** |

## Bilinen Kısıtlar
- **Uçtan uca test tek senaryodur.** Başvuru düzenleme, silme ve ilan arama ekranlarını kapsamaz. Yalnızca Chromium'da ve masaüstü genişliğinde koşar; diğer tarayıcılar ve telefon görünümü otomatik denenmez.
- **Coverage yalnızca backend'i ölçer.** Arayüz için coverage hesaplanmaz.
- **Arayüz birim testleri backend'e bağlanmaz.** API yanıtları sahtedir; gerçek API ile uyumu uçtan uca test doğrular.
- **Jooble'ın gerçek yanıtı otomatik denenmez.** Sağlayıcı yanıt biçimini değiştirirse testler bunu yakalamaz.
- **LLM'in yanıt kalitesi otomatik ölçülmez.** Testler sahte yanıt kullanır; gerçek modelin bir ilanı ne kadar doğru çözümlediğini göstermez.
- **API testlerinin çoğu CI'da da SQLite kullanır.** PostgreSQL'e özgü davranışları entegrasyon, şema ve migration testleri kapsar.
- **Entegrasyon testleri yerelde PostgreSQL olmadan atlanır.** CI'da ise veritabanı yoksa atlanmaz, başarısız olur.
- **Yük testi yoktur.** Çok sayıda eşzamanlı kullanıcıyla performans ölçülmedi.
- **İstek sınırı tek süreç için test edilir.** Sayaçlar bellekte tutulur; birden fazla sunucuya geçilirse ortak bir depo ve yeni testler gerekir.
