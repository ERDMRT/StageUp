# Başvurum — Görev Dağılımı ve Yol Haritası

> Son teslim: **30 Aralık 2026, 23:59**  
> Görev panosu: Trello (bağlantı README'de)  
> Kural: Her kart bir `feature/...` dalında geliştirilir, PR ile `main`'e birleştirilir ve en az bir ekip arkadaşı PR'ı inceler. Herkes kendi commit'ini kendi GitHub hesabıyla atar; Git geçmişi değerlendirmeye dahildir.

## Teknoloji Yığını (öneri — ADR'lerde kesinleşecek)

| Katman | Seçim |
|---|---|
| Backend | Python 3.11, FastAPI, SQLAlchemy 2, Alembic, Pydantic |
| Frontend | React + Vite + TypeScript, Material UI (MUI) |
| Veritabanı | PostgreSQL (canlıda Neon/Supabase ücretsiz plan, yerelde docker-compose) |
| YZ | LLM API (sağlayıcı ADR-02'de seçilecek), anahtar yalnızca `.env` içinde |
| Test / Kalite | pytest, Ruff, ESLint, Playwright (E2E duman testi) |
| DevOps | Docker (tek imaj: backend + derlenmiş frontend), GitHub Actions, Render |

## Roller

GitHub issue başlıklarındaki kod kişiyi gösterir: `[K2-03]` = K2'nin (Hasan) 3. kartı. `[HERKES]` ortak karttır.


| Kod | Kişi | Rol | Sorumlu olduğu alan | Sahibi olduğu doküman |
|---|---|---|---|---|
| K4 | **Erdem** | Proje lideri & DevOps | Repo ayarları, Docker, CI/CD, canlıya alma, demo videosu, teslim dosyaları | `README.md`, `SUBMISSION.json`, demo videosu |
| K1 | **Arda** | Backend altyapı & veritabanı | Proje yapısı, `/health`, loglama, DB modelleri ve migration'lar, kimlik doğrulama (JWT), güvenlik, entegrasyon testleri | `02_ARCHITECTURE.md` |
| K2 | **Hasan** | Backend iş mantığı & test | Başvuru CRUD, durum makinesi (geçiş kuralları), durum geçmişi, yetenek profili API'si, yetki testleri | `01_PRD.md`, `04_TEST_REPORT.md` |
| K3 | **Hüseyin** | YZ entegrasyonu | LLM seçimi, ilan analizi servisi, prompt tasarımı, JSON şema doğrulama, yeniden deneme, uyum skoru algoritması, LLM testleri | `03_AI_WORKFLOW.md`, `AGENTS.md` |
| K5 | **Mücahit** | Frontend & UX | Arayüz taslakları, React + MUI arayüzü, kanban panosu, formlar, ilan analizi ekranı, E2E testi | — |

## İş Yükü Dengesi

Her kişiye 6–7 kart düşüyor ve herkesin payında en az bir "ağır" iş (algoritma, entegrasyon veya altyapı) var. `[HERKES]` (YZ günlüğü katkısı) ortak karttır ve bu sayıya dahil değildir.

| Kod | Kişi | Kart | Ağır işler |
|---|---|:---:|---|
| K1 | Arda | 6 | DB + migration, JWT, entegrasyon testleri |
| K2 | Hasan | 7 | Durum makinesi, CRUD, yetenek API'si |
| K3 | Hüseyin | 6 | LLM servisi, hata yönetimi, uyum skoru algoritması |
| K4 | Erdem | 7 | CI/CD hattı, canlıya alma |
| K5 | Mücahit | 6 | Kanban panosu, analiz ekranı, E2E testi |

## PR Onayı

Onaylayıcı tek bir kişiye bağlı değildir. Her issue'da kartın konusuyla ilgili (çıktısını kullanacak) 2 kişi `onaylayıcı-...` etiketiyle yazılıdır ve **bunlardan herhangi birinin onayı yeterlidir**. PRD, repo ayarları, teslim gibi herkesi ilgilendiren kartlar `onay-herhangi-biri` etiketlidir; ekipten herhangi biri onaylayabilir. Onaylayıcılar müsait değilse ekipten başka biri de onaylayabilir.

## Yol Haritası

Fazlar sırayla ilerler ama bir fazdaki kartlar paralel yürür. Bir sonraki faza geçmek için yalnızca **bağımlılık** sütunundaki kartların bitmiş olması yeterlidir.

### Faz 0 — Kurulum ve Planlama
Çıktı: Herkes repoya erişiyor, boş uygulama canlıda `/health` dönüyor, CI yeşil, PRD ve mimari taslağı hazır.

| Kart | Sorumlu | Bağımlılık |
|---|---|---|
| Repo ayarları: ekibi collaborator ekle, `main` dalını koru (PR zorunlu, CI geçmeli) | Erdem | — |
| Docker iskeleti (tek imaj) ve `docker-compose.yml` (uygulama + PostgreSQL) | Erdem | — |
| GitHub Actions CI: Ruff + pytest + frontend lint/build | Erdem | — |
| Render + Neon hesapları, boş uygulamayı canlıya al | Erdem | Docker iskeleti |
| `01_PRD.md`: problem, hedef kitle, kullanıcı hikayeleri, MVP, kapsam dışı | Hasan | — |
| `02_ARCHITECTURE.md`: bileşen diyagramı, ERD (Mermaid), API özeti, ADR-01 | Arda | PRD taslağı |
| LLM sağlayıcı karşılaştırması ve ADR-02 (ücretsiz kota, JSON çıktı desteği) | Hüseyin | — |
| Arayüz taslakları: giriş, kanban, başvuru detayı, ilan analizi | Mücahit | PRD taslağı |

### Faz 1 — Temel Altyapı
Çıktı: Kullanıcı kayıt olup giriş yapabiliyor; veritabanı şeması migration ile kuruluyor.

| Kart | Sorumlu | Bağımlılık |
|---|---|---|
| FastAPI katmanlı proje yapısı (api / services / repositories / models), `/health`, yapılandırılmış hata loglama | Arda | Faz 0 CI |
| DB modelleri + Alembic migration: `users`, `applications`, `status_history`, `job_analyses`, `user_skills` | Arda | ERD |
| Kayıt / giriş, şifre hash'leme, JWT + testleri | Arda | DB modelleri |
| React + Vite + MUI kurulumu, routing, API istemcisi, giriş/kayıt sayfaları | Mücahit | Arayüz taslakları |

### Faz 2 — Başvuru Yönetimi (Çekirdek İş Mantığı)
Çıktı: Kullanıcı başvurularını kanban panosunda yönetebiliyor; kural dışı geçişler engelleniyor.

| Kart | Sorumlu | Bağımlılık |
|---|---|---|
| Başvuru CRUD API'si (yalnızca kendi başvuruları) + testleri | Hasan | Kimlik doğrulama |
| Durum makinesi: izinli geçişler, geçersiz geçişte `422` + testleri | Hasan | CRUD |
| Durum geçmişi kaydı ve "yaklaşan mülakatlar" endpoint'i + testleri | Hasan | Durum makinesi |
| Kanban panosu (sürükle-bırak), geçersiz geçişte hata bildirimi | Mücahit | CRUD, durum makinesi |
| Başvuru ekleme/düzenleme formu ve detay sayfası (durum geçmişi zaman çizelgesi) | Mücahit | CRUD |

### Faz 3 — YZ Destekli İlan Analizi
Çıktı: İlan metni yapıştırılınca gereksinimler çıkarılıyor, kullanıcının yetenekleriyle uyum yüzdesi gösteriliyor.

| Kart | Sorumlu | Bağımlılık |
|---|---|---|
| Kullanıcı yetenek profili API'si (`user_skills`) + testleri | Hasan | Kimlik doğrulama |
| İlan analizi servisi: prompt + Pydantic JSON şema doğrulaması | Hüseyin | ADR-02 |
| Hata yönetimi: bozuk JSON'da yeniden deneme, zaman aşımı, anlaşılır hata (`502`/`503`) | Hüseyin | Analiz servisi |
| Uyum skoru algoritması (eşleşen / eksik yetenekler, ağırlıklandırma) + birim testleri | Hüseyin | Yetenek profili |
| İlan analizi ekranı: metin yapıştır, sonuç, uyum yüzdesi, eksik yetenekler | Mücahit | Analiz servisi |

### Faz 4 — Kalite, Güvenlik ve Canlı Ürün
Çıktı: Testler anlamlı ve yeşil, uygulama canlıda baştan sona çalışıyor.

| Kart | Sorumlu | Bağımlılık |
|---|---|---|
| Entegrasyon testleri (test veritabanıyla), CI'da coverage raporu | Arda | Faz 2 |
| Yetki kenar durumları: `401`, başkasının başvurusuna erişimde `404` + testleri | Hasan | Faz 2 |
| LLM katmanı için mock'lu testler (CI'da gerçek API çağrılmaz) | Hüseyin | Faz 3 |
| Güvenlik: CORS, analiz endpoint'ine istek sınırı, gizli anahtar taraması | Arda | Faz 1 |
| Uçtan uca duman testi: giriş → başvuru → analiz (Playwright) | Mücahit | Faz 3 |
| Canlı ortamda son deploy, demo hesabı, `/health` ve ana akış kontrolü | Erdem | Tüm fazlar |

### Faz 5 — Dokümantasyon ve Teslim
Çıktı: Teslim edilecek 3 dosya hazır.

| Kart | Sorumlu | Bağımlılık |
|---|---|---|
| Herkes `03_AI_WORKFLOW.md`'ye en az 1 başarılı prompt ve 1 YZ hatası vakası ekler | Herkes | — |
| `03_AI_WORKFLOW.md` son düzenleme | Hüseyin | Herkesin katkısı |
| `04_TEST_REPORT.md` (test stratejisi, komutlar, sonuçlar, bilinen kısıtlar) | Hasan | Faz 4 |
| Demo videosu (3–5 dk, liste dışı) ve zaman damgaları | Erdem | Canlı ürün |
| README son hali, `SUBMISSION.json`, `repo_bundle.txt`, `git_history.txt`, `EkipAdi_Teslim.zip` | Erdem | Hepsi |

## Demo Senaryosu (videoda gösterilecek)
1. Tarayıcı adres çubuğunda canlı URL
2. Giriş → başvuru ekle → kanbanda "Mülakat"a taşı
3. **Hata senaryosu:** "Reddedildi" durumundaki başvuruyu "Mülakat"a taşımaya çalış → `422` ve kullanıcıya açıklama
4. İlan metni yapıştır → uyum yüzdesi ve eksik yetenekler
5. GitHub Actions'ta yeşil CI, kısaca proje dizini ve kullanılan YZ aracı
