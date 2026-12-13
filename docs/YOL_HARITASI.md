# Başvurum — Görev Dağılımı ve Yol Haritası

> Son teslim: **30 Aralık 2026, 23:59**
> Görev takibi: GitHub Issues (kabul kriterleri burada) ve Trello panosu
> Kural: Her kart bir `feature/...` dalında geliştirilir, PR ile `main`'e birleştirilir. Herkes kendi commit'ini kendi GitHub hesabıyla atar; Git geçmişi değerlendirmeye dahildir.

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

Issue başlıklarındaki kod kişiyi gösterir: `[K3-02]` = K3'ün (Hüseyin) 2. kartı. `[HERKES]` ortak karttır.

| Kod | Kişi | Rol | Konular | Sahibi olduğu doküman |
|---|---|---|---|---|
| K1 | **Arda** | Backend altyapı & veritabanı | Mimari ve ADR-01, FastAPI iskeleti ve `/health`, DB modelleri ve migration, kayıt/giriş (JWT), entegrasyon testleri, güvenlik | `02_ARCHITECTURE.md` |
| K2 | **Hasan** | YZ entegrasyonu | LLM seçimi (ADR-02), ilan analizi servisi ve JSON doğrulama, LLM hata yönetimi, uyum skoru algoritması, LLM mock testleri, YZ günlüğü | `03_AI_WORKFLOW.md`, `AGENTS.md`, ADR-02 |
| K3 | **Hüseyin** | Backend iş mantığı & test | PRD, başvuru CRUD API'si, durum makinesi (geçersiz geçişte 422), durum geçmişi ve yaklaşan mülakatlar, yetki testleri, canlıda son kontrol, test raporu | `01_PRD.md`, `04_TEST_REPORT.md` |
| K4 | **Erdem** | Proje lideri, DevOps & full-stack | Repo ayarları, Docker, CI, canlıya alma, **yetenek profili API'si (backend)**, **başvuru formu ve detay sayfası (frontend)**, teslim paketi | `README.md`, `SUBMISSION.json` |
| K5 | **Mücahit** | Frontend & UX | Arayüz taslakları, React + MUI kurulumu, kanban panosu, ilan analizi ekranı, uçtan uca test, demo videosu | Demo videosu |

## İş Yükü Dengesi

Her kart çabaya göre puanlandı: hafif (doküman, ayar, kontrol) = 1, orta = 2, ağır (çekirdek algoritma, büyük özellik) = 3. Herkes 12–13 puanda ve herkesin hem ürün kodu hem de ağır bir işi var. Erdem yalnızca yönetim işi yapmasın diye ona bir backend (yetenek API'si) ve bir frontend (başvuru formu) özelliği verildi; demo videosu Mücahit'e, canlıda son kontrol test sorumlusu Hüseyin'e geçti. `[HERKES]` kartı bu hesaba dahil değildir.

| Kod | Kişi | Kart | Çaba puanı | Ağır işler |
|---|---|:---:|:---:|---|
| K1 | Arda | 6 | 13 | DB + migration, JWT |
| K2 | Hasan | 6 | 12 | LLM servisi, uyum skoru algoritması |
| K3 | Hüseyin | 7 | 12 | CRUD, durum makinesi |
| K4 | Erdem | 7 | 12 | Docker + CI + deploy hattı, yetenek API'si, başvuru formu |
| K5 | Mücahit | 6 | 12 | Kanban panosu, ilan analizi ekranı |

## PR Onayı

Onaylayıcı tek bir kişiye bağlı değildir. Her issue'da kartın konusuyla ilgili (çıktısını kullanacak) 2 kişi `onaylayıcı-...` etiketiyle yazılıdır ve **bunlardan herhangi birinin onayı yeterlidir**. PRD, repo ayarları, demo, teslim gibi herkesi ilgilendiren kartlar `onay-herhangi-biri` etiketlidir; ekipten herhangi biri onaylayabilir. Onaylayıcılar müsait değilse ekipten başka biri de onaylayabilir.

## Yol Haritası

Aşamalar sırayla ilerler ama bir aşamadaki kartlar paralel yürür. Bir karta başlamak için yalnızca **bağımlılık** sütunundaki kartların bitmiş olması yeterlidir.

### Aşama 0 — Kurulum ve Planlama
Çıktı: Herkes repoya erişiyor, boş uygulama canlıda `/health` dönüyor, CI yeşil, PRD ve mimari taslağı hazır.

| Kod | Kart | Sorumlu | Onaylayıcı | Bağımlılık | Issue |
|---|---|---|---|---|---|
| K4-01 | Repo ayarları: collaborator'lar ve main dal koruması | K4 Erdem | Ekipten herhangi biri | — | #2 |
| K4-02 | Docker iskeleti ve docker-compose | K4 Erdem | K1 Arda veya K5 Mücahit | — | #3 |
| K4-03 | GitHub Actions CI: lint, test, build | K4 Erdem | K1 Arda veya K5 Mücahit | — | #4 |
| K4-04 | Canlı ortam: Render + Neon PostgreSQL | K4 Erdem | K1 Arda veya K3 Hüseyin | K4-02 | #5 |
| K3-01 | docs/01_PRD.md | K3 Hüseyin | Ekipten herhangi biri | — | #6 |
| K1-01 | docs/02_ARCHITECTURE.md ve ADR-01 | K1 Arda | K3 Hüseyin veya K2 Hasan | K3-01 | #7 |
| K2-01 | LLM sağlayıcı seçimi ve ADR-02 | K2 Hasan | K1 Arda veya K4 Erdem | — | #8 |
| K5-01 | Arayüz taslakları | K5 Mücahit | K3 Hüseyin veya K2 Hasan | K3-01 | #9 |

### Aşama 1 — Temel Altyapı
Çıktı: Kullanıcı kayıt olup giriş yapabiliyor; veritabanı şeması migration ile kuruluyor.

| Kod | Kart | Sorumlu | Onaylayıcı | Bağımlılık | Issue |
|---|---|---|---|---|---|
| K1-02 | FastAPI katmanlı yapı, /health ve hata loglama | K1 Arda | K3 Hüseyin veya K2 Hasan | K4-03 | #10 |
| K1-03 | Veritabanı modelleri ve Alembic migration | K1 Arda | K3 Hüseyin veya K2 Hasan | K1-01, K1-02 | #11 |
| K1-04 | Kayıt / giriş ve JWT | K1 Arda | K3 Hüseyin veya K5 Mücahit | K1-03 | #12 |
| K5-02 | Frontend kurulumu ve giriş/kayıt sayfaları | K5 Mücahit | K4 Erdem veya K1 Arda | K5-01 | #13 |

### Aşama 2 — Başvuru Yönetimi
Çıktı: Kullanıcı başvurularını kanban panosunda yönetebiliyor; kural dışı geçişler engelleniyor.

| Kod | Kart | Sorumlu | Onaylayıcı | Bağımlılık | Issue |
|---|---|---|---|---|---|
| K3-02 | Başvuru CRUD API'si | K3 Hüseyin | K1 Arda veya K5 Mücahit | K1-04 | #14 |
| K3-03 | Durum makinesi ve geçiş kuralları | K3 Hüseyin | K5 Mücahit veya K1 Arda | K3-02 | #15 |
| K3-04 | Durum geçmişi ve yaklaşan mülakatlar | K3 Hüseyin | K4 Erdem veya K5 Mücahit | K3-03 | #16 |
| K5-03 | Kanban panosu (sürükle-bırak) | K5 Mücahit | K3 Hüseyin veya K1 Arda | K3-03, K5-02 | #17 |
| K4-05 | Başvuru formu ve detay sayfası | K4 Erdem | K3 Hüseyin veya K5 Mücahit | K3-02, K3-04 | #18 |

### Aşama 3 — YZ Destekli İlan Analizi
Çıktı: İlan metni yapıştırılınca gereksinimler çıkarılıyor, kullanıcının yetenekleriyle uyum yüzdesi gösteriliyor.

| Kod | Kart | Sorumlu | Onaylayıcı | Bağımlılık | Issue |
|---|---|---|---|---|---|
| K4-06 | Yetenek profili API'si | K4 Erdem | K2 Hasan veya K5 Mücahit | K1-04 | #19 |
| K2-02 | İlan analizi servisi ve JSON şema doğrulaması | K2 Hasan | K1 Arda veya K5 Mücahit | K2-01 | #20 |
| K2-03 | LLM hata yönetimi: yeniden deneme ve zaman aşımı | K2 Hasan | K5 Mücahit veya K1 Arda | K2-02 | #21 |
| K2-04 | Uyum skoru algoritması | K2 Hasan | K4 Erdem veya K5 Mücahit | K4-06, K2-02 | #22 |
| K5-04 | İlan analizi ekranı | K5 Mücahit | K2 Hasan veya K4 Erdem | K2-02, K2-04 | #23 |

### Aşama 4 — Kalite, Güvenlik ve Canlı Ürün
Çıktı: Testler anlamlı ve yeşil, uygulama canlıda baştan sona çalışıyor.

| Kod | Kart | Sorumlu | Onaylayıcı | Bağımlılık | Issue |
|---|---|---|---|---|---|
| K1-05 | Entegrasyon testleri ve coverage | K1 Arda | K3 Hüseyin veya K4 Erdem | K3-04 | #24 |
| K3-05 | Yetki kenar durumları testleri | K3 Hüseyin | K1 Arda veya K4 Erdem | K3-02 | #25 |
| K2-05 | LLM katmanı için mock'lu testler | K2 Hasan | K4 Erdem veya K3 Hüseyin | K2-03 | #26 |
| K1-06 | Güvenlik sertleştirmesi | K1 Arda | K4 Erdem veya K2 Hasan | K1-04 | #27 |
| K5-05 | Uçtan uca duman testi (Playwright) | K5 Mücahit | K3 Hüseyin veya K4 Erdem | K5-04 | #28 |
| K3-06 | Canlıda son deploy ve kontrol | K3 Hüseyin | Ekipten herhangi biri | K1-05, K5-05 | #29 |

### Aşama 5 — Dokümantasyon ve Teslim
Çıktı: Teslim edilecek 3 dosya hazır.

| Kod | Kart | Sorumlu | Onaylayıcı | Bağımlılık | Issue |
|---|---|---|---|---|---|
| HERKES | Herkes: 03_AI_WORKFLOW.md katkısı | Herkes | Ekipten herhangi biri | — | #30 |
| K2-06 | docs/03_AI_WORKFLOW.md son düzenleme | K2 Hasan | Ekipten herhangi biri | HERKES | #31 |
| K3-07 | docs/04_TEST_REPORT.md | K3 Hüseyin | K4 Erdem veya K1 Arda | K1-05 | #32 |
| K5-06 | Demo videosu ve zaman damgaları | K5 Mücahit | Ekipten herhangi biri | K3-06 | #33 |
| K4-07 | Teslim paketi | K4 Erdem | Ekipten herhangi biri | K2-06, K3-07, K5-06 | #34 |

## Demo Senaryosu (videoda gösterilecek)
1. Tarayıcı adres çubuğunda canlı URL
2. Giriş → başvuru ekle → kanbanda "Mülakat"a taşı
3. **Hata senaryosu:** "Reddedildi" durumundaki başvuruyu "Mülakat"a taşımaya çalış → `422` ve kullanıcıya açıklama
4. İlan metni yapıştır → uyum yüzdesi ve eksik yetenekler
5. GitHub Actions'ta yeşil CI, kısaca proje dizini ve kullanılan YZ aracı
