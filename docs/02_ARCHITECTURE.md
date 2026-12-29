# Sistem Mimarisi ve Tasarım — StageUp

> Sorumlu: Arda

Bu doküman StageUp'ın bileşenlerini, veritabanı şemasını, API sözleşmesini ve bunların arkasındaki kararları anlatır. Kod ile doküman ayrışırsa doküman güncellenir; uç nokta ekleyen ya da tablo değiştiren her PR bu dosyayı da değiştirir.

## Sistem Mimarisi

StageUp tek bir Docker imajı olarak çalışır: FastAPI hem JSON API'yi hem de derlenmiş React arayüzünü sunar. Kalıcı veri PostgreSQL'de durur; dışarıya yalnızca ilan analizi için LLM sağlayıcısına ve ilan araması için Jooble'a çıkılır.

```mermaid
flowchart LR
    user(["Kullanıcı (tarayıcı)"])

    subgraph render["Render: tek Docker imajı"]
        spa["React + Vite + MUI<br/>derlenmiş statik dosyalar"]
        subgraph backend["FastAPI backend (src/backend)"]
            api["api/<br/>router'lar, JWT kontrolü, hata yakalayıcılar"]
            services["services/<br/>iş kuralları, durum makinesi, uyum skoru"]
            repos["repositories/<br/>veritabanı sorguları"]
            models["models/<br/>SQLAlchemy modelleri"]
            llm["services/llm_client<br/>LLMClient arayüzü"]
            search["services/job_search<br/>JoobleClient"]
        end
    end

    db[("PostgreSQL<br/>canlıda Neon")]
    provider["LLM sağlayıcısı<br/>ADR-02"]
    jooble["Jooble API<br/>ilan araması"]
    ci["GitHub Actions<br/>lint, test, build"]

    user -->|HTTPS| spa
    spa -->|"/api/... JSON + JWT"| api
    api --> services
    services --> repos
    repos --> models
    models -->|SQL| db
    services --> llm
    llm -->|HTTPS| provider
    api --> search
    search -->|HTTPS| jooble
    ci -.->|"main'e birleşince deploy"| render
```

### Bileşenler

| Bileşen | Sorumluluk | Konum |
|---|---|---|
| Arayüz | Giriş/kayıt, kanban panosu, başvuru formu, ilan analizi ekranı. Token'ı her isteğe ekler. | `src/frontend/` |
| `api/` | HTTP katmanı: router'lar, istek/yanıt şemaları, `get_current_user` bağımlılığı, hata yakalayıcılar. İş kuralı ve veritabanı sorgusu içermez. | `src/backend/api/` |
| `services/` | İş kuralları: başvuru durum makinesi, ilan analizi, uyum skoru, kimlik doğrulama. HTTP'den ve SQL'den habersizdir. | `src/backend/services/` |
| `repositories/` | Veritabanı erişimi. Her sorgu kullanıcı kimliğiyle filtrelenir. | `src/backend/repositories/` |
| `models/` | SQLAlchemy 2 tablo modelleri. Şema değişiklikleri Alembic migration'ı ile yapılır. | `src/backend/models/` |
| `schemas/` | Pydantic şemaları: API gövdeleri ve LLM çıktısının doğrulaması. | `src/backend/schemas/` |
| `prompts/` | LLM prompt dosyaları. Kodun içine gömülmez. | `src/backend/prompts/` |
| LLM istemcisi | `LLMClient` arayüzü ve sağlayıcıya özel gerçeklemesi. Testlerde sahtesi kullanılır. | `src/backend/services/llm_client.py` |
| İlan arama istemcisi | Jooble'ın resmî API'sinde arama yapar, sonucu temizler. Yalnızca arama metni gönderilir, sonuçlar kaydedilmez. `JOOBLE_API_KEY` yoksa özellik kapalıdır. | `src/backend/services/job_search.py` |

Bağımlılık yönü tektir: `api → services → repositories → models`. Bir katman yalnızca bir altındakini çağırır; router içinde doğrudan veritabanı sorgusu yazılmaz.

### Bir isteğin yolu: ilan analizi

1. Arayüz, ilan metnini `POST /api/analyses` ile gönderir; istek başlığında JWT vardır.
2. `api/` token'ı doğrular, gövdeyi Pydantic ile kontrol eder ve servisi çağırır.
3. Servis yalnızca ilan metnini LLM'e gönderir. Kullanıcının yetenek profili sağlayıcıya gitmez.
4. LLM yanıtı Pydantic şemasıyla doğrulanır. Şemaya uymayan yanıt yeniden denenir, yine uymazsa `502` döner ve veritabanına hiçbir şey yazılmaz.
5. Uyum skoru, doğrulanmış gereksinimler ile kullanıcının `user_skills` kayıtlarından uygulama içinde hesaplanır.
6. Sonuç `job_analyses` tablosuna yazılır ve arayüze döner.

### Ortak kurallar

- **Yapılandırma:** Tüm ayarlar ortam değişkenlerinden Pydantic Settings ile okunur. Değişkenlerin listesi `.env.example` dosyasındadır; gizli değerler koda ve Git'e girmez.
- **Kimlik doğrulama:** `POST /api/auth/login` süreli bir JWT döner. Korumalı uç noktalar `Authorization: Bearer <token>` başlığını bekler. Şifreler Argon2id ile hash'lenir, düz metin saklanmaz.
- **Sahiplik:** Kullanıcı yalnızca kendi kayıtlarını görür. Başkasına ait ya da var olmayan kayıt için aynı `404` döner; böylece bir kaydın var olup olmadığı dışarıdan anlaşılamaz.
- **Hata biçimi:** Tüm hatalar `{"detail": "..."}` gövdesiyle döner. Doğrulama hatalarında (`422`) `detail`, FastAPI'nin alan bazlı hata listesidir; girilen değer yanıta yazılmaz. Beklenmeyen hatalar global yakalayıcıda loglanır ve iç ayrıntı sızdırmadan `500` döner.
- **Loglama:** Loglar JSON biçiminde standart çıktıya yazılır. İlan metni, ham LLM yanıtı, şifre ve token loglanmaz.
- **Migration:** Container açılırken `alembic upgrade head` çalışır; uygulama ancak şema güncelse istek kabul eder.
- **Güvenlik:** CORS yalnızca arayüzün adresine açıktır. `POST /api/analyses` ve `GET /api/jobs` kullanıcı başına, `POST /api/auth/login` e-posta başına istek sınırına tabidir. CI'da gizli anahtar taraması çalışır.

### Dağıtım

| Ortam | Uygulama | Veritabanı |
|---|---|---|
| Yerel | `docker compose up --build` | docker-compose içindeki PostgreSQL |
| CI | GitHub Actions: Ruff, pytest, arayüz lint + build, Docker build | Entegrasyon testleri için PostgreSQL servis container'ı |
| Canlı | Render üzerinde Docker servisi; `main`'e birleşen ve CI'dan geçen kod deploy edilir | Neon PostgreSQL; bağlantı adresi yalnızca Render ortam değişkeninde |

## Veritabanı Şeması (ERD)

```mermaid
erDiagram
    USERS ||--o{ APPLICATIONS : "sahip"
    USERS ||--o{ USER_SKILLS : "sahip"
    USERS ||--o{ JOB_ANALYSES : "sahip"
    APPLICATIONS ||--o{ STATUS_HISTORY : "kayıt"
    APPLICATIONS |o--o| JOB_ANALYSES : "analiz"

    USERS {
        int id PK
        varchar email UK "küçük harfe çevrilerek saklanır"
        varchar password_hash "Argon2id"
        varchar full_name "opsiyonel"
        timestamptz created_at
    }

    APPLICATIONS {
        int id PK
        int user_id FK
        varchar company "şirket"
        varchar position "pozisyon"
        varchar job_url "ilan linki, opsiyonel"
        date applied_at "başvuru tarihi"
        text notes "opsiyonel"
        varchar status "applied, interview, offer, rejected"
        timestamptz interview_at "mülakat tarihi, opsiyonel"
        timestamptz created_at
        timestamptz updated_at
    }

    STATUS_HISTORY {
        int id PK
        int application_id FK
        varchar from_status "ilk kayıtta boş"
        varchar to_status
        timestamptz changed_at
    }

    JOB_ANALYSES {
        int id PK
        int user_id FK
        int application_id FK "opsiyonel, benzersiz"
        text job_text "analiz edilen ilan metni"
        text position "LLM çıktısı, opsiyonel"
        text experience "LLM çıktısı, opsiyonel"
        jsonb required_skills "zorunlu yetenekler"
        jsonb preferred_skills "tercih edilen yetenekler"
        smallint match_score "uyum yüzdesi, 0-100, opsiyonel"
        jsonb matched_skills "eşleşen yetenekler, opsiyonel"
        jsonb missing_skills "eksik yetenekler, opsiyonel"
        varchar llm_model "analizi üreten model"
        timestamptz created_at
    }

    USER_SKILLS {
        int id PK
        int user_id FK
        varchar name "kullanıcının yazdığı ad"
        varchar normalized_name "karşılaştırma için"
        varchar level "beginner, intermediate, advanced; opsiyonel"
        timestamptz created_at
    }
```

### Tablo notları

- **`users`**: `email` benzersizdir; aynı e-posta ile ikinci kayıt `409` döner.
- **`applications`**: `status` dört değerden birini alır: `applied` (Başvuruldu), `interview` (Mülakat), `offer` (Teklif), `rejected` (Ret). Değer veritabanında `CHECK` kısıtıyla da korunur. Durum, başvuru düzenleme uç noktasıyla değiştirilemez; yalnızca durum makinesinden geçer.
- **`status_history`**: Her durum değişikliği için bir satır yazılır. Başvuru oluşturulurken `from_status` boş, `to_status` `applied` olan ilk satır eklenir. Başvuru silinince geçmişi de silinir (`ON DELETE CASCADE`).
- **`job_analyses`**: Analiz önce başvurudan bağımsız oluşur, sonra bir başvuruya bağlanabilir; bu yüzden `application_id` boş olabilir ve sahiplik `user_id` ile tutulur. Bir başvurunun en fazla bir analizi olur. Başvuru silinince analiz silinmez, bağlantısı boşaltılır (`ON DELETE SET NULL`). Yetenek listeleri ve skor, analiz anındaki profilin görüntüsüdür; profil sonradan değişse de eski analiz değişmez. Skor hesaplanana kadar uyum alanları boştur.
- **`user_skills`**: `normalized_name`, adın fazla boşlukları atılmış ve ortak `fold_text` fonksiyonuyla harf farkı giderilmiş halidir (`İletişim` = `iletişim`). `(user_id, normalized_name)` benzersizdir; aynı yetenek ikinci kez eklenince `409` döner.

### İndeksler

| Tablo | İndeks | Kullanıldığı yer |
|---|---|---|
| `applications` | `(user_id, status)` | Kanban panosu |
| `applications` | `(user_id, interview_at)` | Yaklaşan mülakatlar |
| `status_history` | `(application_id, changed_at)` | Durum geçmişi zaman çizelgesi |
| `job_analyses` | `(user_id, created_at)` | Kullanıcının analizleri |

## API Özeti

`GET /health` dışındaki tüm uç noktalar `/api` öneki altındadır. Arayüz ve API aynı adresten sunulduğu için önek, tarayıcıdaki sayfa yollarını (ör. `/applications`) API yollarından ayırır; kullanıcı bir sayfayı yenilediğinde JSON yerine arayüz gelir.

**Kimlik** sütununda "JWT" yazan uç noktalar `Authorization: Bearer <token>` ister; token yoksa ya da geçersizse `401` döner. Gövdesi olan her uç nokta, doğrulama hatasında `422` döner.

### Sistem

| Metot | Yol | Açıklama | Kimlik | Başarılı | Hata |
|---|---|---|---|---|---|
| `GET` | `/health` | Uygulama ve veritabanı bağlantı durumu. Gövde: `{"status": "ok", "database": "ok"}`; veritabanına ulaşılamazsa `database` alanı `"down"` olur. | — | `200` | — |

### Kimlik doğrulama

| Metot | Yol | Açıklama | Kimlik | Başarılı | Hata |
|---|---|---|---|---|---|
| `POST` | `/api/auth/register` | Yeni kullanıcı oluşturur. | — | `201` | `409` e-posta kayıtlı, `422` |
| `POST` | `/api/auth/login` | E-posta ve şifreyi doğrular, JWT döner. | — | `200` | `401` hatalı e-posta ya da şifre, `422`, `429` çok fazla hatalı deneme |
| `GET` | `/api/auth/me` | Token sahibinin bilgileri. | JWT | `200` | `401` |

### Başvurular

| Metot | Yol | Açıklama | Kimlik | Başarılı | Hata |
|---|---|---|---|---|---|
| `GET` | `/api/applications` | Kullanıcının tüm başvuruları. | JWT | `200` | `401` |
| `POST` | `/api/applications` | Başvuru oluşturur; durum `applied` başlar. | JWT | `201` | `401`, `422` |
| `GET` | `/api/applications/upcoming` | Mülakatı henüz gelmemiş ve sonuçlanmamış (Teklif ya da Ret olmayan) başvurular, mülakat tarihine göre sıralı. | JWT | `200` | `401` |
| `GET` | `/api/applications/{id}` | Tek başvuru. | JWT | `200` | `401`, `404` |
| `PATCH` | `/api/applications/{id}` | Şirket, pozisyon, link, tarih, not ve mülakat tarihini günceller. Mülakat tarihi saat dilimiyle gönderilir (ör. `2027-01-15T14:30:00+03:00`). Durumu değiştirmez. | JWT | `200` | `401`, `404`, `422` |
| `DELETE` | `/api/applications/{id}` | Başvuruyu ve durum geçmişini siler. | JWT | `204` | `401`, `404` |
| `PATCH` | `/api/applications/{id}/status` | Durumu değiştirir ve geçmişe kayıt ekler. | JWT | `200` | `401`, `404`, `422` geçersiz geçiş (ör. Ret → Mülakat) |
| `GET` | `/api/applications/{id}/history` | Başvurunun durum geçmişi, eskiden yeniye: `from_status`, `to_status`, `changed_at`. | JWT | `200` | `401`, `404` |

### Yetenek profili

| Metot | Yol | Açıklama | Kimlik | Başarılı | Hata |
|---|---|---|---|---|---|
| `GET` | `/api/skills` | Kullanıcının yetenekleri. | JWT | `200` | `401` |
| `POST` | `/api/skills` | Yetenek ekler; ad normalize edilir. | JWT | `201` | `401`, `409` yetenek zaten var, `422` |
| `DELETE` | `/api/skills/{id}` | Yeteneği siler. | JWT | `204` | `401`, `404`, `422` geçersiz id |

### İlan analizi

| Metot | Yol | Açıklama | Kimlik | Başarılı | Hata |
|---|---|---|---|---|---|
| `POST` | `/api/analyses` | İlan metnini analiz eder, gereksinimleri ve uyum yüzdesini döner, sonucu kaydeder. Gövdede opsiyonel `application_id` ile bir başvuruya bağlanır. | JWT | `201` | `401`, `404` başvuru bulunamadı, `409` başvurunun zaten bir analizi var, `422`, `429` istek sınırı aşıldı, `502` LLM yanıtı kullanılamadı, `503` LLM'e ulaşılamadı |
| `GET` | `/api/analyses/{id}` | Kayıtlı analiz. | JWT | `200` | `401`, `404` |
| `PATCH` | `/api/analyses/{id}` | Var olan analizi bir başvuruya bağlar. | JWT | `200` | `401`, `404`, `409` başvurunun zaten bir analizi var, `422` |

`GET /api/analyses/{id}` ve `PATCH /api/analyses/{id}` görev kartlarında tanımlı değildir; "analizi bir başvuruya bağlama" (K5-04) için önerilmiştir ve K2-02 ile K5-04 sırasında kesinleşecektir.

### İlan arama

| Metot | Yol | Açıklama | Kimlik | Başarılı | Hata |
|---|---|---|---|---|---|
| `GET` | `/api/jobs` | Jooble'da ilan arar, ilk sonuç sayfasını döner. Sorgu: `keywords` (zorunlu), `location` (boşsa tüm Türkiye). `snippet` yalnızca özettir; uyum yüzdesi bundan hesaplanmaz. | JWT | `200` | `401`, `422`, `429` istek sınırı aşıldı, `503` arama kapalı ya da Jooble'a ulaşılamadı |
| `GET` | `/api/jobs/availability` | İlan aramasının açık olup olmadığı: `{"available": true}`. Arayüz, kapalıysa menü bağlantısını göstermez. | JWT | `200` | `401` |

Jooble'ın ücretsiz planı anahtar başına günde 100 istek verir ve bu kota bütün kullanıcılarca paylaşılır; kullanıcı başına saatte 10 arama sınırı bu yüzden vardır.

## Mimari Kararlar (ADR)
### ADR-01: Veritabanı olarak PostgreSQL (SQLite yerine)
- **Bağlam:** StageUp'ın kullanıcıları, başvuruları, durum geçmişi ve ilan analizleri birbirine bağlı ilişkisel verilerdir. Uygulama Render'ın ücretsiz planında Docker container'ı olarak çalışacak. Bu planda kalıcı disk yoktur: container her deploy'da ve her yeniden başlatmada sıfırdan kurulur. Ekip beş kişi ve süre kısa olduğu için kurulumu en basit seçenek olan SQLite de değerlendirildi.
- **Karar:** Veritabanı PostgreSQL'dir. Yerelde docker-compose içindeki PostgreSQL, CI'da servis container'ı, canlıda Neon kullanılır. Erişim SQLAlchemy 2 ile, şema değişiklikleri Alembic migration'larıyla yapılır.
- **Gerekçe:**
  - SQLite verisi container'ın diskinde tek dosyadır; Render her deploy'da bu dosyayı siler. Canlıda veriyi korumak için uygulamanın dışında duran bir veritabanı şart.
  - Yerel, CI ve canlı aynı veritabanı motorunu kullanınca "bende çalışıyordu" türü fark kalmaz. SQLite ile geliştirip PostgreSQL'e deploy etmek, tip ve kısıt farkları yüzünden hatanın ancak canlıda görülmesi demektir.
  - Yetenek listeleri `jsonb` sütununda, zaman bilgileri `timestamptz` ile saklanır; durum değerleri `CHECK`, yetenek tekrarları benzersizlik kısıtıyla veritabanında da korunur.
  - Neon'un ücretsiz planı bu projenin veri hacmi için yeterlidir ve ek maliyet getirmez.
- **Değerlendirilen alternatifler:**
  - *SQLite:* Kurulum gerektirmez, ama canlıda veri kalıcı olmaz ve canlı ortamdan farklı bir motorla test etmek gerekir.
  - *Render PostgreSQL:* Uygulamayla aynı yerde durur, ancak ücretsiz veritabanları sınırlı süre sonra silinir; teslim ve değerlendirme sürecinde veri kaybı riski taşır.
- **Sonuçlar:**
  - Yerel geliştirme için Docker gerekir; `docker compose up` uygulamayı ve veritabanını birlikte ayağa kaldırır.
  - Neon kullanılmayan veritabanını uyutur; uyanırken ilk bağlantı gecikebilir. Bu yüzden bağlantı havuzu kopmuş bağlantıyı kullanmadan önce sınar ve `/health` veritabanına ulaşamasa da `200` dönüp durumu gövdede bildirir. Aksi halde Render, veritabanı uyanırken uygulamayı sağlıksız sayıp yeniden başlatırdı.
  - Modellerdeki tipler veritabanından bağımsız tanımlanır; böylece repository birim testleri bellek içi SQLite ile hızlı çalışabilir, entegrasyon testleri ise CI'da gerçek PostgreSQL üzerinde koşar.

### ADR-02: LLM Sağlayıcı Seçimi (Hasan)

StageUp, kullanıcının yapıştırdığı Türkçe veya İngilizce ilan metninden pozisyonu, deneyim gereksinimini ve zorunlu ya da tercih edilen yetenekleri çıkarır. Demo için ücretsiz API erişimi ve uygulamanın doğrulayabileceği yapılandırılmış bir yanıt gerekir.

#### Sağlayıcı karşılaştırması

| Sağlayıcı ve model | Ücretsiz API kotası | JSON çıktı desteği | Hız | Türkçe başarımı |
|---|---|---|---|---|
| Groq · `openai/gpt-oss-20b` | Yayımlanan ücretsiz plan sınırları dakikada 10 istek ve 8.000 token, günde 100 istek ve 200.000 token. Kuruluşun etkin kotası panelden kontrol edilir. [Kota belgesi](https://console.groq.com/docs/rate-limits) | `json_schema` ve `strict: true` ile şemaya bağlı üretim. [Yapılandırılmış çıktı](https://console.groq.com/docs/structured-outputs) | Model kartında yaklaşık 1.000 token/sn. [Model kartı](https://console.groq.com/docs/model/openai/gpt-oss-20b) | Model kartında çok dilli MMMLU ortalaması %75,7. StageUp ilanları için Türkçe doğruluk ölçümü bekliyor. [Model kartı](https://console.groq.com/docs/model/openai/gpt-oss-20b) |
| Google Gemini API · `gemini-3.5-flash-lite` | Uygun projelerde ücretsiz katman var. Etkin istek ve token sınırları AI Studio’da gösterilir. [Fiyatlandırma](https://aistudio.google.com/docs/pricing#gemini-3.5-flash-lite) · [Kota belgesi](https://aistudio.google.com/docs/rate-limits) | JSON Schema’nın desteklenen alt kümesiyle yapılandırılmış çıktı. [Yapılandırılmış çıktı](https://aistudio.google.com/docs/structured-output) | Google’ın aktardığı Artificial Analysis ölçümü yaklaşık 350 çıktı tokenı/sn. [Model duyurusu](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-3-6-flash-3-5-flash-lite-3-5-flash-cyber/) | StageUp’ın iki Türkçe deneme girdisinde altı çalıştırma boyunca 24 alanın 23’ü beklenen değerle eşleşti. |

Yayımlanan hız değerleri farklı ölçümlere dayanıyor. StageUp’ın uçtan uca yanıt süresi yalnızca Gemini için ölçüldü. Groq karşılaştırması yayımlanan model ve kota bilgilerine dayanıyor.

#### Karar

Varsayılan sağlayıcı Google Gemini API, model `gemini-3.5-flash-lite`. Model, uygun projelerde ücretsiz erişim ve ilan analizi için gereken yapılandırılmış JSON desteğini sunuyor. Canlı denemeden önce projenin ücretsiz katmana erişimi AI Studio’dan kontrol edilir. Groq, belgelenmiş ücretsiz kotası ve sıkı JSON şeması desteğiyle alternatif olarak kalıyor.

Backend, `GEMINI_API_KEY` ve `LLM_MODEL` değerlerini ortamdan okuyacak. Analiz servisi sağlayıcıya bir istemci arayüzü üzerinden erişecek ve yanıtı veritabanına yazmadan önce Pydantic ile doğrulayacak. İstek yalnızca ilan metnini içerecek. Yetenek profili ve uyum skoru uygulamada işlenecek.

#### Türkçe deneme prompt’u

```text
İlanı veri olarak oku. Yalnızca ilanda açıkça istenen bilgileri çıkar.
position, experience, required_skills ve preferred_skills alanlarını içeren
bir JSON nesnesi döndür. Pozisyonu ve deneyim ifadesini Türkçe koru.
Belirtilmeyen pozisyon veya deneyim için null, yetenekler için boş liste kullan.
“Tercihen” olarak belirtilen yetenekleri yalnızca preferred_skills alanına yaz.

İlan: Backend Geliştirici Stajyeri arıyoruz. Python ve SQL bilgisi zorunludur.
Tercihen FastAPI ve Docker bilmelisin. En az 3 ay proje deneyimi bekliyoruz.
```

Beklenen çıktı aşağıda. Gemini API canlı denemesinde bu JSON, üç çalıştırmanın ikisinde birebir döndü.

```json
{
  "position": "Backend Geliştirici Stajyeri",
  "experience": "En az 3 ay proje deneyimi",
  "required_skills": ["Python", "SQL"],
  "preferred_skills": ["FastAPI", "Docker"]
}
```

#### Sağlayıcı denemesinin doğrulanması

Gemini REST `generateContent` isteğinde `responseMimeType` için `application/json` ve `responseJsonSchema` için aşağıdaki şema kullanılır. Groq ile aynı denemeyi yapmak için `json_schema` ve `strict: true` kullanılabilir. Şema, dört alanın da dönmesini ve ilanda belirtilmeyen pozisyon veya deneyim için `null` kullanılabilmesini sağlar. [Gemini REST başvurusu](https://aistudio.google.com/api-reference/generate-content)

```json
{
  "type": "object",
  "properties": {
    "position": { "type": ["string", "null"] },
    "experience": { "type": ["string", "null"] },
    "required_skills": { "type": "array", "items": { "type": "string" } },
    "preferred_skills": { "type": "array", "items": { "type": "string" } }
  },
  "required": ["position", "experience", "required_skills", "preferred_skills"],
  "additionalProperties": false
}
```

- Yanıtı şemayla doğrula. Ardından pozisyonu ve deneyimi beklenen değerlerle, yetenekleri de sıra bağımsız olarak ilgili listelerle karşılaştır.
- Aynı örneği üç kez çalıştır. Her çalıştırmada doğru çıkarılan alan sayısını (0–4) ve istek başlangıcından yanıtın tamamen alınmasına kadar geçen süreyi kaydet. Sağlayıcı başına ortanca yanıt süresini raporla.
- Deneyim cümlesini çıkararak denemeyi tekrarla. Bu durumda `experience` değeri `null` olmalı ve diğer üç alan aynı kalmalı.

#### Canlı Gemini API sonucu

18 Aralık 2026’da `gemini-3.5-flash-lite` ile yapılan altı isteğin tamamı HTTP 200 döndü ve yanıtlar şemayı geçti. Süreler istemcide, isteğin başlangıcından yanıt gövdesinin tamamı alınıncaya kadar ölçüldü.

| Türkçe deneme girdisi | Beklenen değerlerle eşleşen alanlar | Uçtan uca süreler | Ortanca |
|---|---:|---|---:|
| Orijinal ilan | 4/4, 3/4, 4/4 | 2.113 ms, 748 ms, 4.705 ms | 2.113 ms |
| Deneyim cümlesi çıkarılmış ilan | 4/4, 4/4, 4/4 | 850 ms, 2.117 ms, 885 ms | 885 ms |

Bir çalıştırmada deneyim alanı “En az 3 ay proje deneyimi” yerine “En az 3 ay” döndü. Deneyim cümlesi çıkarılmış ilanın üç yanıtında da `experience` değeri `null` oldu. Pozisyon ve iki yetenek listesi altı çalıştırmanın tamamında beklenen değerlerle eşleşti.
