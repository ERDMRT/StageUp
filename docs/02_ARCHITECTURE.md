# Sistem Mimarisi ve Tasarım — Başvurum

> Sorumlu: Arda

## Sistem Mimarisi
```mermaid
graph LR
    Client[Tarayıcı - React + MUI] --> API[FastAPI Backend]
    API --> DB[(PostgreSQL)]
    API --> LLM[LLM API]
```

## Veritabanı Şeması (ERD)
```mermaid
erDiagram
    USERS ||--o{ APPLICATIONS : sahip
    USERS ||--o{ USER_SKILLS : sahip
    APPLICATIONS ||--o{ STATUS_HISTORY : kayit
    APPLICATIONS ||--o| JOB_ANALYSES : analiz
```

## API Özeti
- `GET /health` - Sistem durumu kontrolü
- (Diğer uç noktaları ekleyin: `/auth/*`, `/applications`, `/applications/{id}/status`, `/skills`, `/analyses`)

## Mimari Kararlar (ADR)
### ADR-01: Karar Başlığı
- **Bağlam:** ...
- **Karar:** ...
- **Gerekçe:** ...

### ADR-02: LLM Sağlayıcı Seçimi (Hasan)

StageUp, kullanıcının yapıştırdığı Türkçe veya İngilizce ilan metninden pozisyonu, deneyim gereksinimini ve zorunlu ya da tercih edilen yetenekleri çıkarır. Demo için ücretsiz API erişimi ve uygulamanın doğrulayabileceği yapılandırılmış bir yanıt gerekir.

#### Sağlayıcı karşılaştırması

| Sağlayıcı ve model | Ücretsiz API kotası | JSON çıktı desteği | Hız | Türkçe başarımı |
|---|---|---|---|---|
| Groq · `openai/gpt-oss-20b` | Yayımlanan ücretsiz plan sınırları dakikada 10 istek ve 8.000 token, günde 100 istek ve 200.000 token. Kuruluşun etkin kotası panelden kontrol edilir. [Kota belgesi](https://console.groq.com/docs/rate-limits) | `json_schema` ve `strict: true` ile şemaya bağlı üretim. [Yapılandırılmış çıktı](https://console.groq.com/docs/structured-outputs) | Model kartında yaklaşık 1.000 token/sn. [Model kartı](https://console.groq.com/docs/model/openai/gpt-oss-20b) | Model kartında çok dilli MMMLU ortalaması %75,7. StageUp ilanları için Türkçe doğruluk ölçümü bekliyor. [Model kartı](https://console.groq.com/docs/model/openai/gpt-oss-20b) |
| Google Gemini API · `gemini-3.5-flash-lite` | Uygun projelerde ücretsiz katman var. Etkin istek ve token sınırları AI Studio’da gösterilir. [Fiyatlandırma](https://aistudio.google.com/docs/pricing#gemini-3.5-flash-lite) · [Kota belgesi](https://aistudio.google.com/docs/rate-limits) | JSON Schema’nın desteklenen alt kümesiyle yapılandırılmış çıktı. [Yapılandırılmış çıktı](https://aistudio.google.com/docs/structured-output) | Google’ın aktardığı Artificial Analysis ölçümü yaklaşık 350 çıktı tokenı/sn. [Model duyurusu](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-3-6-flash-3-5-flash-lite-3-5-flash-cyber/) | Google modeli çeviri ve basit veri işleme için konumlandırıyor. StageUp ilanları için Türkçe doğruluk ölçümü bekliyor. [Model kartı](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite) |

Hız değerleri farklı ölçümlere dayanıyor. StageUp için her iki sağlayıcıya aynı ilan ve şemayla istek gönderip toplam yanıt süresi ve doğru çıkarılan alanlar karşılaştırılacak. Türkçe kontrolde özellikle “tercihen” ifadesinin sınıflandırılması, deneyim süresi ve Türkçe karakterlerin korunması değerlendirilecek.

#### Karar

Varsayılan sağlayıcı Groq, model `openai/gpt-oss-20b`. Yayımlanan ücretsiz kota demo için bir başlangıç sınırı veriyor ve model sıkı JSON şeması desteği sunuyor. Kota kuruluş genelinde paylaşılıyor. Gemini, aynı ilanlarla değerlendirilmek üzere alternatif olarak kalıyor.

Backend, `LLM_API_KEY` ve `LLM_MODEL` değerlerini ortamdan okuyacak. Analiz servisi sağlayıcıya bir istemci arayüzü üzerinden erişecek ve yanıtı veritabanına yazmadan önce Pydantic ile doğrulayacak. İstek yalnızca ilan metnini içerecek. Yetenek profili ve uyum skoru uygulamada işlenecek.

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

Beklenen çıktı, Codex ile yapılan örnek analizden alınmıştır. Groq ve Gemini API denemeleri bekliyor.

```json
{
  "position": "Backend Geliştirici Stajyeri",
  "experience": "En az 3 ay proje deneyimi",
  "required_skills": ["Python", "SQL"],
  "preferred_skills": ["FastAPI", "Docker"]
}
```

#### Sağlayıcı denemesinin doğrulanması

Aynı prompt’u ve aşağıdaki JSON şemasını iki modele de gönder. Groq’ta `json_schema` ve `strict: true`, Gemini’de JSON çıktı ve yapılandırılmış çıktı şeması kullan. Şema, dört alanın da dönmesini ve ilanda belirtilmeyen pozisyon veya deneyim için `null` kullanılabilmesini sağlar.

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
