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
