# StageUp

## Proje Özeti
StageUp, öğrencilerin ve yeni mezunların staj/iş başvurularını tek yerden takip etmesini sağlayan bir web uygulamasıdır. Başvurular kanban panosunda (Başvuruldu → Mülakat → Teklif / Ret) yönetilir. Kullanıcı bir ilan metnini yapıştırdığında, yapay zeka ilandaki gereksinimleri çıkarır ve kullanıcının yetenekleriyle uyum yüzdesini hesaplar.

## Canlı Erişim
- **Canlı Uygulama:** https://stageup-y0cv.onrender.com
- **Health Check:** https://stageup-y0cv.onrender.com/health

## Ekip

| Kişi | Rol |
|---|---|
| K1 Arda | Backend altyapı & veritabanı |
| K2 Hasan | YZ entegrasyonu |
| K3 Hüseyin | Backend iş mantığı & test |
| K4 Erdem | Proje lideri, DevOps & full-stack |
| K5 Mücahit | Frontend & UX |

Görev dağılımı ve yol haritası: [docs/YOL_HARITASI.md](docs/YOL_HARITASI.md)  
Görev panosu (Trello): _(bağlantı eklenecek)_

## Kurulum ve Çalıştırma
```bash
cp .env.example .env
docker compose up --build
```

Uygulama `http://localhost:8000` adresinde açılır; `http://localhost:8000/health` `{"status": "ok", "database": "ok"}` dönmelidir. Veritabanı tabloları açılışta kendiliğinden kurulur.

- Durdurmak için: `docker compose down` (veriler kalır; silmek için `docker compose down -v`).
- Bilgisayarınızda 5432 portu doluysa `.env` dosyasına `POSTGRES_PORT=5433` ekleyin.

## Geliştirme Akışı
`main` dalı korumalıdır: doğrudan push yapılamaz, her değişiklik PR ile gelir.

1. Kartını al, issue'daki dal adıyla (`feature/...`) yeni dal aç.
2. Kodu ve testini yaz, yerelde `ruff check . && pytest` çalıştır.
3. PR aç; açıklamaya `Closes #<issue no>` yaz (şablon otomatik gelir).
4. PR'ın birleşmesi için şu kontrollerin hepsi yeşil olmalı:
   - **Backend (lint + test)** ve **Docker build** (CI/CD)
   - **PR onay kontrolü**: issue'daki onaylayıcılar PR'a otomatik reviewer olarak eklenir; içlerinden birinin "Approve" vermesi gerekir. `onay-herhangi-biri` etiketli kartlarda ekipten herhangi biri onaylayabilir.
5. Yeni commit atılırsa önceki onay düşer, yeniden onay gerekir.

> Herkes kendi GitHub kullanıcı adını `.github/reviewers.json` dosyasına eklemeli; aksi halde onay kontrolü o kişinin onayını tanıyamaz.
