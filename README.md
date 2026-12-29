# StageUp

[![CI/CD](https://github.com/ERDMRT/StageUp/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/ERDMRT/StageUp/actions/workflows/ci.yml?query=branch%3Amain)

## Proje Özeti
StageUp, öğrencilerin ve yeni mezunların staj/iş başvurularını tek yerden takip etmesini sağlayan bir web uygulamasıdır. Başvurular kanban panosunda (Başvuruldu → Mülakat → Teklif / Ret) yönetilir. Kullanıcı bir ilan metnini yapıştırdığında, yapay zeka ilandaki gereksinimleri çıkarır ve kullanıcının yetenekleriyle uyum yüzdesini hesaplar.

- **Kanban panosu:** Kart sürüklenerek durum değiştirilir. Kural dışı geçiş (ör. Ret → Mülakat) açıklayıcı bir hatayla reddedilir.
- **Başvuru detayı:** Düzenleme, mülakat tarihi, durum geçmişi ve silme. Yaklaşan mülakatlar panoda listelenir.
- **İlan analizi:** İlandaki yetenekler yapay zekayla çıkarılır; eşleşen ve eksik yetenekler uyum yüzdesiyle gösterilir.
- **İlan arama:** Jooble'dan ilan bulunur ve tek tıkla panoya eklenir.

**Teknolojiler:** FastAPI, SQLAlchemy ve PostgreSQL · React, TypeScript ve Material UI · Google Gemini API · Docker, GitHub Actions ve Render

## Canlı Erişim
- **Canlı Uygulama:** https://stageup-y0cv.onrender.com
- **Health Check:** https://stageup-y0cv.onrender.com/health

Ücretsiz sunucu bir süre kullanılmayınca uykuya geçer; ilk açılış 30–60 saniye sürebilir.

## Ekip

| Kişi | Rol |
|---|---|
| K1 Ahmet Arda Öztürk | Backend altyapı & veritabanı |
| K2 Hasan Recep Müslim | YZ entegrasyonu |
| K3 Hüseyin Kocagöz | Backend iş mantığı & test |
| K4 Erdem Murat | Proje lideri, DevOps & full-stack |
| K5 Muhammet Mücahit Aydın | Frontend & UX |

Görev dağılımı ve yol haritası: [docs/YOL_HARITASI.md](docs/YOL_HARITASI.md)  
Görev kartları: [GitHub Issues](https://github.com/ERDMRT/StageUp/issues?q=is%3Aissue)

## Kurulum ve Çalıştırma
```bash
cp .env.example .env
docker compose up --build
```

Uygulama `http://localhost:8000` adresinde açılır; `http://localhost:8000/health` `{"status": "ok", "database": "ok"}` dönmelidir. Veritabanı tabloları açılışta kendiliğinden kurulur.

- İlan analizi için `.env` dosyasında `GEMINI_API_KEY`, ilan arama için `JOOBLE_API_KEY` gerekir. Anahtarlar olmadan uygulamanın geri kalanı çalışır.
- Durdurmak için: `docker compose down` (veriler kalır; silmek için `docker compose down -v`).
- Bilgisayarınızda 5432 portu doluysa `.env` dosyasına `POSTGRES_PORT=5433` ekleyin.

## Testler
```bash
pip install -r requirements.txt -r requirements-dev.txt
ruff check . && pytest

cd src/frontend
npm ci
npm run lint && npm run test && npm run build
```

PostgreSQL'li entegrasyon testleri ve uçtan uca test dahil bütün komutlar ve sonuçlar: [docs/04_TEST_REPORT.md](docs/04_TEST_REPORT.md)

## Dokümanlar
- [Ürün gereksinimleri (PRD)](docs/01_PRD.md)
- [Sistem mimarisi](docs/02_ARCHITECTURE.md)
- [Yapay zeka kullanım günlüğü](docs/03_AI_WORKFLOW.md)
- [Test raporu](docs/04_TEST_REPORT.md)
- [Yapay zeka asistanı kuralları](AGENTS.md)

## Geliştirme Akışı
`main` dalı korumalıdır: doğrudan push yapılamaz, her değişiklik PR ile gelir.

1. Kartını al, issue'daki dal adıyla (`feature/...`) yeni dal aç.
2. Kodu ve testini yaz, yukarıdaki test komutlarını yerelde çalıştır.
3. PR aç; açıklamaya `Closes #<issue no>` yaz (şablon otomatik gelir).
4. PR'ın birleşmesi için **Backend (lint + test)**, **Frontend (lint + build)** ve **Docker build** yeşil olmalı ve ekipten en az bir kişi onaylamalı.
   - **PR onay kontrolü** birleştirmeyi engellemez, doğru kişinin onayladığını gösterir: issue'daki onaylayıcılar PR'a otomatik reviewer olarak eklenir; içlerinden birinin "Approve" vermesi gerekir. `onay-herhangi-biri` etiketli kartlarda ekipten herhangi biri onaylayabilir.
5. Yeni commit atılırsa önceki onay düşer, yeniden onay gerekir.

> Herkes kendi GitHub kullanıcı adını `.github/reviewers.json` dosyasına eklemeli; aksi halde onay kontrolü o kişinin onayını tanıyamaz.
