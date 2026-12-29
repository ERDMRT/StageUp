# Arayüz Taslakları — StageUp

> Sorumlu: K5 Mücahit · Issue: #9

Bu doküman StageUp web uygulamasının dört ana ekranına ait arayüz taslaklarını (wireframe), tasarım kararlarını, kullanıcı akışlarını ve durum (boş / yükleniyor / hata) kurallarını içerir. Tasarımlar React + TypeScript + Material UI (MUI) ile uygulanacaktır.

## Tasarım Sistemi Kararları

- **Renk Paleti:** Ana aksiyon rengi `#4F46E5` (Indigo), üst çubuk `#1E293B` (Slate), arka plan `#F1F5F9`, kart yüzeyi `#FFFFFF`.
- **Durum Renkleri:**
  - `Başvuruldu`: `#3B82F6` (Mavi)
  - `Mülakat`: `#F59E0B` (Kehribar)
  - `Teklif`: `#10B981` (Yeşil)
  - `Ret`: `#EF4444` (Kırmızı)
- **Tipografi:** `Inter`, `Segoe UI`, sistem sans-serif yığını; yüksek kontrast ve net hiyerarşi.
- **MUI Bileşen Eşlemesi:** `AppBar`, `Card`, `Paper`, `TextField`, `Button`, `Chip`, `Alert`, `LinearProgress`, `Skeleton`, `Dialog`, `Select`.

## Ekran 1 — Giriş ve Kayıt (`/login`, `/register`)

![Giriş ve Kayıt ekranları taslağı](wireframes/01-giris-kayit.svg)

- **Giriş (`/login`):** E-posta ve şifre doğrulaması, yükleniyor durumunda pasif buton ve gösterge, `401` (hatalı kimlik bilgisi) ve `429` (çok fazla deneme) uyarıları.
- **Kayıt (`/register`):** Opsiyonel ad soyad, e-posta, en az 8 karakterli şifre ve şifre tekrarı. `409` (e-posta kayıtlı) ve `422` (doğrulama hatası) durumları alan/banner düzeyinde gösterilir. Başarılı kayıt sonrası kullanıcı otomatik giriş yapılarak Kanban panosuna yönlendirilir.

## Ekran 2 — Kanban Panosu (`/`)

![Kanban panosu taslağı](wireframes/02-kanban-panosu.svg)

- **4 Durum Sütunu:** Başvuruldu, Mülakat, Teklif, Ret.
- **Sürükle-Bırak:** Kart farklı sütuna bırakıldığında `PATCH /api/applications/{id}/status` çağrılır.
- **Geçersiz Geçiş (422):** Backend kuralı ihlal edilirse (ör. `Ret → Mülakat`), kart eski sütununa anında geri döner ve backend'den gelen açıklayıcı `detail` mesajı görünür bir `Alert` içinde gösterilir.
- **Boş ve Yükleniyor Durumları:** İlk yüklemede sütun bazlı `Skeleton`, hiç başvuru olmadığında "İlk Başvurunu Ekle" boş durum kartı, boş sütunlarda yönlendirici mesaj.
- **Hızlı Aksiyonlar:** Her kartta "Detay" (`/applications/:id`) ve "İlan Analizi" (`/analyses?applicationId=:id`) bağlantıları ile yeni başvuru ekleme modalı bulunur.

## Ekran 3 — Başvuru Formu ve Detay Sayfası (`/applications/:id`)

![Başvuru detay ve formu taslağı](wireframes/03-basvuru-detay-formu.svg)

- **Form (K4-05 referansı):** Şirket, pozisyon, opsiyonel `http/https` ilan linki, başvuru tarihi, opsiyonel mülakat tarihi ve notlar. Durum bu formdan değiştirilmez (durum makinesi kuralı).
- **Silme Onayı:** Silme aksiyonu onay diyalogu ile korunur (`DELETE /api/applications/{id}`).
- **Durum Geçmişi:** `GET /api/applications/{id}/history` çıktısı kronolojik zaman çizelgesi olarak gösterilir.
- **Yaklaşan Mülakatlar:** `GET /api/applications/upcoming` listesi en yakın tarihe göre sıralı kartlar halinde sunulur (`Teklif` ve `Ret` hariç).

## Ekran 4 — İlan Analizi ve Yetenek Profili (`/analyses`)

![İlan analizi ekranı taslağı](wireframes/04-ilan-analizi.svg)

- **İlan Metni Girişi:** 20.000 karakter sınırı sayaçlı çok satırlı metin alanı, opsiyonel başvuru bağlama seçicisi (`?applicationId=` parametresiyle otomatik seçim) ve yükleniyor göstergesi.
- **Uyum Yüzdesi ve Çipler:** Sayısal uyum yüzdesi ile renk kodlu `LinearProgress`, eşleşen yetenekler için yeşil, eksik zorunlu yetenekler için kırmızı, eksik tercih edilen yetenekler için kehribar çipler.
- **Yetenek Profili Paneli:** `GET/POST/DELETE /api/skills` ile yetenek ekleme/silme, opsiyonel seviye seçimi ve `409` tekrar ekleme uyarısı.
- **Hata Durumları:** `409`, `422`, `429` (`Retry-After`), `502` ve `503` yanıtları kullanıcı dostu Türkçe `Alert` mesajları ile gösterilir.
