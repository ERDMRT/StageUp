# Ürün Gereksinim Dokümanı (PRD) — StageUp

> Sorumlu: Hüseyin

StageUp, staj ve iş başvurularını tek bir kanban panosunda toplayan ve ilan metnini yapay zeka ile analiz edip kullanıcının yetenekleriyle karşılaştıran bir web uygulamasıdır. Bu doküman ürünün **neyi, kim için** yaptığını anlatır; **nasıl** yapıldığı [02_ARCHITECTURE.md](02_ARCHITECTURE.md) dosyasındadır.

## Problem
Öğrenciler aynı dönemde çok sayıda staj/iş ilanına başvuruyor ve süreci takip etmekte zorlanıyor:

- **Dağınık bilgi:** İlan linki, başvuru tarihi ve notlar farklı yerlerde duruyor; hangi şirkete ne zaman başvurulduğu unutuluyor.
- **Belirsiz aşama:** Hangi başvurunun mülakatta, hangisinin sonuçlanmış olduğu tek bakışta görülemiyor; mülakat tarihi gözden kaçabiliyor.
- **Uygunluğu ölçememe:** İlan metni uzun ve düzensiz olduğunda zorunlu ve tercih edilen yetenekleri ayırmak, eksikleri görmek zaman alıyor.

StageUp bu üç soruya tek yerden cevap verir: *Nerelere başvurdum? Hangi aşamadayım? Bu ilana ne kadar uygunum?*

## Hedef Kitle
Staj veya ilk iş arayan üniversite öğrencileri ve yeni mezunlar.

- Aynı anda birden fazla başvuru yürütürler ve her birinin aşaması farklıdır.
- İş deneyimleri azdır; ilanın istediği yeteneklerden hangilerinin kendilerinde eksik olduğunu bilmek isterler.
- Uygulamayı bireysel kullanırlar: her kullanıcı yalnızca kendi kayıtlarını görür. İşverenler ve kariyer merkezleri hedef kitlede değildir.

## Kullanıcı Hikayeleri

### H1 — Hesap
Bir öğrenci olarak, e-posta ve şifreyle kayıt olup giriş yapmak istiyorum; böylece başvurularımı yalnızca ben görürüm.
- Aynı e-postayla ikinci kez kayıt olunamaz.
- Başka bir kullanıcının kaydına erişmeye çalışan kişi, kayıt hiç yokmuş gibi "bulunamadı" yanıtı alır.

### H2 — Başvuru kaydı
Bir öğrenci olarak, başvurumu şirket, pozisyon, ilan linki, başvuru tarihi ve notla kaydetmek, sonradan düzenlemek ve silmek istiyorum; böylece bilgiler tek yerde durur.
- Yeni başvuru "Başvuruldu" durumunda başlar.
- Hatalı veya eksik bilgi girilirse başvuru kaydedilmez ve hangi alanın hatalı olduğu gösterilir.

### H3 — Kanban panosu
Bir öğrenci olarak, başvurularımı durumlarına göre sütunlarda görmek ve sürükleyerek taşımak istiyorum; böylece hangi aşamada olduğumu tek bakışta bilirim.
- Sütunlar: Başvuruldu, Mülakat, Teklif, Ret.
- Kurallara aykırı bir taşıma (ör. Ret → Mülakat) reddedilir, kart eski yerine döner ve nedeni açıklanır.

### H4 — Durum geçmişi
Bir öğrenci olarak, bir başvurunun hangi tarihte hangi duruma geçtiğini görmek istiyorum; böylece sürecin ne kadar sürdüğünü takip ederim.
- Başvurunun oluşturulması ve her durum değişikliği tarihiyle birlikte kaydedilir.

### H5 — Yaklaşan mülakatlar
Bir öğrenci olarak, mülakat tarihi yaklaşan başvurularımı bir listede görmek istiyorum; böylece mülakatlarıma zamanında hazırlanırım.
- Liste mülakat tarihine göre sıralıdır.

### H6 — Yetenek profili
Bir öğrenci olarak, yeteneklerimi ve istersem seviyelerini profilime eklemek istiyorum; böylece ilanlarla karşılaştırma bana özel yapılır.
- Aynı yetenek, büyük/küçük harf farkıyla bile ikinci kez eklenemez.

### H7 — İlan analizi
Bir öğrenci olarak, ilan metnini yapıştırıp istenen yeteneklerin çıkarılmasını istiyorum; böylece uzun ilanı satır satır incelemek zorunda kalmam.
- Pozisyon, deneyim beklentisi, zorunlu ve tercih edilen yetenekler ayrı ayrı gösterilir.
- Yapay zeka hizmeti yanıt vermezse ya da kullanılamaz bir yanıt dönerse anlaşılır bir hata gösterilir; doğrulanmamış sonuç kaydedilmez.

### H8 — Uyum yüzdesi
Bir öğrenci olarak, ilanla uyum yüzdemi ve eksik yeteneklerimi görmek istiyorum; böylece başvurup başvurmayacağıma ve neyi öğrenmem gerektiğine karar veririm.
- Zorunlu yetenekler, tercih edilenlerden daha ağırlıklıdır.
- Eşleşen ve eksik yetenekler ayrı listelenir.

### H9 — İlan arama
*MVP'den sonra eklendi.*
Bir öğrenci olarak, uygulamadan çıkmadan ilan aramak ve başvurduğum ilanı tek tıkla panoya eklemek istiyorum; böylece bilgileri elle yazmak zorunda kalmam.
- İlanlar Jooble'ın resmî API'sinden gelir, ilan siteleri kazınmaz.
- İlan araması kapalıysa uygulamanın geri kalanı çalışmaya devam eder.

## MVP Kapsamı

| Özellik | İçerik | Hikaye |
|---|---|---|
| Kayıt / giriş | E-posta ve şifreyle hesap; kullanıcıya özel veri | H1 |
| Başvuru yönetimi | Ekleme, listeleme, düzenleme, silme | H2 |
| Kanban panosu | Dört durum sütunu, sürükle-bırak, kurallı durum geçişleri | H3 |
| Durum geçmişi | Başvuru detayında zaman çizelgesi | H4 |
| Yaklaşan mülakatlar | Mülakat tarihi alanı ve tarihe göre sıralı liste | H5 |
| Yetenek profili | Yetenek ekleme, listeleme, silme; opsiyonel seviye | H6 |
| YZ ile ilan analizi | Metinden pozisyon, deneyim ve yeteneklerin çıkarılması | H7 |
| Uyum yüzdesi | 0–100 arası skor, eşleşen ve eksik yetenekler | H8 |
| İlan arama (sonradan eklendi) | Jooble üzerinden arama, ilanı panoya ekleme | H9 |

MVP, bir kullanıcı canlı adreste şu akışı baştan sona tamamlayabildiğinde hazırdır: giriş yapar, başvuru ekler, başvuruyu "Mülakat"a taşır, kural dışı bir geçişte açıklayıcı hata görür, bir ilan metni yapıştırıp uyum yüzdesini ve eksik yeteneklerini görür.

## Kapsam Dışı
- **E-posta / SMS bildirimi:** Yaklaşan mülakatlar yalnızca uygulama içinde listelenir.
- **Mobil uygulama:** Ürün yalnızca web uygulamasıdır.
- **İlan sitelerinden otomatik veri çekme (scraping):** İlan metnini kullanıcı kendisi yapıştırır; ilan linki yalnızca kayıt amacıyla saklanır.
- **İlan sitesine otomatik başvuru gönderme:** StageUp başvuruyu takip eder, kullanıcı adına başvuru yapmaz.
- **İşveren tarafı ve paylaşım:** İşveren hesabı, ekip hesabı ve başvuruların başkalarıyla paylaşılması yoktur.
