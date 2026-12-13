# Başvurum

## Proje Özeti
Başvurum, öğrencilerin ve yeni mezunların staj/iş başvurularını tek yerden takip etmesini sağlayan bir web uygulamasıdır. Başvurular kanban panosunda (Başvuruldu → Mülakat → Teklif / Ret) yönetilir. Kullanıcı bir ilan metnini yapıştırdığında, yapay zeka ilandaki gereksinimleri çıkarır ve kullanıcının yetenekleriyle uyum yüzdesini hesaplar.

## Canlı Erişim
- **Canlı Uygulama:** _(canlıya alınınca eklenecek)_
- **Health Check:** _(canlıya alınınca eklenecek)_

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

## Geliştirme Akışı
1. Trello'dan kartını al, `feature/kisa-aciklama` dalı aç.
2. Kodu ve testini yaz, yerelde lint + test çalıştır.
3. PR aç, bir ekip arkadaşından onay al, CI yeşilse `main`'e birleştir.
