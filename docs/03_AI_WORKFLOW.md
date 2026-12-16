# Yapay Zeka Kullanım ve Hata Günlüğü — Başvurum

> Sorumlu: Hasan (her ekip üyesi kendi vakasını ekler)

## Kullanılan YZ Araçları
Kullandığınız araçlar (Cursor, Copilot, Codex CLI vb.) ve kullanım amaçları.

- **Hasan — Codex.** Proje yol haritası ile GitHub issue’larını incelemek, LLM sağlayıcılarının resmî belgelerini karşılaştırmak ve ADR-02’yi hazırlamak için kullandım.

## Başarılı Prompt Örnekleri
YZ'den en yüksek verimi aldığınız 2–3 örnek prompt ve elde ettiğiniz sonuç.

### Hasan — Kişi 2 iş sırasını çıkarma

> Projeyi analiz et Kişi 2'yim ve sonrasında sırasıyla issues'larımıza başlayalım

Codex, yol haritasını GitHub’daki kartlarla eşleştirdi. Bağımlılığı olmayan #8’i ilk iş olarak belirledi ve #20’nin #8’i beklediğini gösterdi. #8’in kabul kriterlerine göre Groq ve Gemini’yi karşılaştıran ADR taslağını hazırladı.

## YZ Hataları ve İnsan Müdahalesi
YZ'nin halüsinasyon gördüğü veya hatalı kod/mimari ürettiği en az 1 somut vaka, bunu nasıl tespit ettiğiniz ve nasıl düzelttiğiniz.

### Hasan — Sağlayıcı araştırmasında ücretsiz API koşulu

Codex, ilk araştırma sorgularında ücretsiz API kotasını zorunlu bir filtre olarak kullanmadı. Bu yüzden sonuçlara ücretli veya kullanımdan kaldırılmakta olan modeller de girdi. GitHub’daki #8’in kabul kriteri ile sağlayıcıların güncel fiyatlandırma ve kota sayfaları karşılaştırılınca sorun ortaya çıktı. Karşılaştırma, ücretsiz API katmanı belgelenen Groq GPT-OSS 20B ve Gemini 3.5 Flash-Lite ile sınırlandı.

Canlı API denemesini bekletme kararı verdim. Bunun üzerine Codex, Türkçe ilan örneğini ADR’ye beklenen JSON çıktısı olarak ekledi ve sağlayıcı denemelerinin beklediğini kaydetti. Böylece örnek, Groq veya Gemini’nin Türkçe doğruluk ölçümü olarak sunulmadı.
