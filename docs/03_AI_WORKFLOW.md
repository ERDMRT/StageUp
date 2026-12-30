# Yapay Zeka Kullanım ve Hata Günlüğü — StageUp

> Sorumlu: Hasan. Her kayıt, adı yazan ekip üyesine aittir.

## Kullanılan YZ Araçları

- **Hasan — Codex.** Proje yol haritası ile GitHub issue’larını incelemek, LLM sağlayıcılarının resmî belgelerini karşılaştırmak ve ADR-02’yi hazırlamak için kullandım.
- **Hasan — Gemini 3.5 Flash-Lite.** İlan metninden pozisyon, deneyim ve yetenek gereksinimlerini yapılandırılmış JSON olarak çıkarmayı denedim.
- **Hasan — Claude Code.** Uyum skorunu, ilan analizi uç noktasını ve LLM testlerini yazdırmak, Arda’nın PR’larını incelemek ve kodu gerçek Gemini ile PostgreSQL’e karşı denemek için kullandım.
- **Arda — Claude Code.** K1 kartlarının (mimari doküman, backend iskeleti, veritabanı, kimlik doğrulama, güvenlik, entegrasyon testleri) kodunu, testlerini ve PR açıklamalarını hazırlatmak için kullandım.
- **Erdem — Claude Code.** CI hattını, Docker kurulumunu, yetenek profili API’sini ve repo ayarlarını hazırlatmak, ekip arkadaşlarımın PR’larını incelemek için kullandım.
- **Mücahit — Antigravity.** K5 kartlarının (arayüz taslakları, React + TypeScript + MUI kurulumu, sürükle-bırak Kanban panosu, ilan analizi ekranı ve Playwright uçtan uca testleri) tasarımını, kodunu, testlerini ve PR akışını yürütmek için kullandım.
- **Hüseyin — Claude Code.** K3 kartlarının (PRD, başvuru API'si, durum makinesi, durum geçmişi, yetki testleri, test raporu) kodunu, testlerini ve PR'larını hazırlatmak, ekip arkadaşlarımın PR'larını incelemek için kullandım.

## Başarılı Prompt Örnekleri

### Hasan — Kişi 2 iş sırasını çıkarma

> Projeyi analiz et Kişi 2'yim ve sonrasında sırasıyla issues'larımıza başlayalım

Codex, yol haritasını GitHub’daki kartlarla eşleştirdi. Bağımlılığı olmayan #8’i ilk iş olarak belirledi ve #20’nin #8’i beklediğini gösterdi. #8’in kabul kriterlerine göre Groq ve Gemini’yi karşılaştıran ADR taslağını hazırladı.

### Hasan — Ekip arkadaşının PR’larını inceleyip kendi işine devam etme

> Arda'nın PR'larını incele bizden onay bekleyen varsa kontrol et ve işlerimize devam edelim

Claude Code, hangi PR’larda onaylayıcı olduğumu issue etiketlerinden çıkardı, kodu okudu ve üç dalın testlerini ayrı kopyalarda çalıştırdı. #44’te vereceğim onayın sayılmayacağını, çünkü `.github/reviewers.json` dosyasında kullanıcı adımın boş olduğunu buldu. Ardından #20’nin eksik kriteri olan `POST /api/analyses` ucunu Arda’nın dalının üzerine yazdı. PR’ları onaylamadan ve kodu GitHub’a göndermeden önce bana sordu.

### Arda — Repodan kendi görevlerini çıkarıp başlatma

> Bu repoyu klonla, benim görevlerimi yapmaya başla. Benden onay bekleyen bir şey varsa incele. Issue'lara bakabilirsin görevlerime.

Issue'lar kimseye atanmamıştı; Claude Code görevlerimi `kişi-1-arda` etiketinden ve yol haritasından çıkardı, bağımlılık sırasını kurdu. Onayımı bekleyen üç PR'ı okudu ve #35'te, `Closes` yazamayan ortak kart PR'larının onay kontrolünden geçemeyeceğini buldu. Ardından ilk kart olan mimari dokümanı yazdı.

### Erdem — Sınırları baştan çizilen iş devri

> Yalnızca verilen işi yap. Takılırsan sor. Yeni karta başlamadan önce özet verip onayımı iste.

Claude Code verilen iki PR’ı açtı, sonra durup sıradaki kart için özet verdi ve onayımı bekledi. README’de `main` dalı korumalı yazıyordu, ama GitHub’da koruma olmadığını buldu. Korumayı ben onayladıktan sonra kurdu.

### Mücahit — Issue, bağımlılık ve PR akışını baştan sona yürütme

> Bu projeyi buraya çek, daha sonra README'yi oku ve bana ait olan tüm görevleri yapmaya başla. GitHub issue'larına bak, PR ve branch aç ve insanların onayını bekle.

Asistan önce repo kurallarını, `AGENTS.md` ve `ci.yml` dosyasını okuyup K5-01'den K5-05'e kadar olan bağımlılık zincirini çıkardı. Demo videosu kartının (`#33`) henüz tamamlanmamış `#29` (canlıda son kontrol) kartına bağlı olduğunu ayırt edip erken PR açmadı. Her kart için kendi dalında ayrı PR açtı ve yığılı (stacked) PR'larda birleştirme sırasını açıkça belirtti.

### Hüseyin — Ajanın sınırlarını tek cümlede çizme

> Ajan kendi kartlarını gönderir ve PR açar; birleştirmez, başkasına dokunmaz.

Claude Code, 2 saatte bir çalışan ajanın talimatını bu sınırlarla güncelledi. Ajan sonrasında durum makinesi (#59) ve durum geçmişi (#60) PR'larını testleriyle, test raporunu da #67 ile açtı. Hiçbirini kendisi birleştirmedi.

## Nerede Hız Kazandık

### Erdem — Kod ve test yazma

Başvuru formu, detay sayfası ve yaklaşan mülakatlar listesi ([#75](https://github.com/ERDMRT/StageUp/pull/75)) karta başladıktan yaklaşık 15 dakika sonra PR olarak açıldı ve aynı gün birleşti. Bu ekranları kapsayan 42 arayüz testini de Claude Code aynı PR’da yazdı. Yetenek profili API’sinin üç ucu ve testleri de ([#53](https://github.com/ERDMRT/StageUp/pull/53)) tek PR’da hazırlandı.

Hız, kontrolü gereksiz kılmadı. Form tarayıcıda denenince “Vazgeç” düğmesinin yarım yazılmış mülakat tarihini silmediği görüldü; önce bu hatayı yakalayan test yazıldı, sonra düzeltildi.

### Erdem — Kurulum ve ayarlar

CI hattı, tek komutla çalışan Docker kurulumu ve canlıya alma ([#35](https://github.com/ERDMRT/StageUp/pull/35), [#52](https://github.com/ERDMRT/StageUp/pull/52), [#58](https://github.com/ERDMRT/StageUp/pull/58)) ayar dosyalarıyla uğraşılan işlerdi. Dosyaları Claude Code yazdı. Render ve Neon hesaplarını ben açtım, anahtarları ben girdim; hangi alana ne yazılacağını adım adım ona sordum.

### Erdem — Belge ve son kontrol

Teslimden önce repoyu ödev metniyle madde madde karşılaştırmayı Claude Code’a yaptırdım. README’deki kurulum adımlarını temiz bir kopyada çalıştırdı. Ödevdeki `repomix` komutunun `ci.yml` dosyasını ve test raporunu paketten çıkardığını da bu kontrolde buldu.

Aynı işlerin elle ne kadar süreceğini ölçmedik, bu yüzden bir hız oranı vermiyoruz.

## YZ Hataları ve İnsan Müdahalesi

### Hasan — Sağlayıcı araştırmasında ücretsiz API koşulu

Codex, ilk araştırma sorgularında ücretsiz API kotasını zorunlu bir filtre olarak kullanmadı. Bu yüzden sonuçlara ücretli veya kullanımdan kaldırılmakta olan modeller de girdi. GitHub’daki #8’in kabul kriteri ile sağlayıcıların güncel fiyatlandırma ve kota sayfaları karşılaştırılınca sorun ortaya çıktı. Karşılaştırma, ücretsiz API katmanı belgelenen Groq GPT-OSS 20B ve Gemini 3.5 Flash-Lite ile sınırlandı.

Canlı API denemesini bekletme kararı verdim. Bunun üzerine Codex, Türkçe ilan örneğini ADR’ye beklenen JSON çıktısı olarak ekledi ve sağlayıcı denemelerinin beklediğini kaydetti. Böylece örnek, Groq veya Gemini’nin Türkçe doğruluk ölçümü olarak sunulmadı.

### Hasan — Gemini’nin deneyim koşulunu eksik çıkarması

[#8’deki canlı denemede](https://github.com/ERDMRT/StageUp/pull/36) aynı Türkçe ilanı Gemini 3.5 Flash-Lite’a üç kez gönderdik. İlanda “En az 3 ay proje deneyimi” isteniyordu. Bir yanıtta `experience` alanı “En az 3 ay” olarak döndü. JSON şeması bu değeri metin olarak kabul etti, ancak model deneyimin türünü atlamıştı.

Yanıtı ilandaki ifadeyle karşılaştırıp eksik alanı deneme sonuçlarına kaydettik. Orijinal ilan için alan eşleşmeleri sırasıyla 4/4, 3/4 ve 4/4 oldu. İlan analizi servisinde deneyimin hem süresini hem türünü korumayı prompt’ta açıkça istemek ve bu örneği içerik kontrolünde kullanmak, vakadan çıkardığımız aksiyon.

### Hasan — Türkçe “İ” harfinin tekrar ayıklamayı bozması

Claude Code ile yazdığımız ilan analizi şeması, yetenek tekrarlarını `casefold()` ile karşılaştırıyordu. Python “İ” harfini “i” ve ayrı bir nokta karakterine çevirdiği için “İletişim” ile “iletişim” farklı sayılıyor, aynı yetenek hem zorunlu hem tercih edilen listede kalabiliyordu. Testlerimizde yalnızca “Python” ve “SQL” gibi örnekler olduğu için hata görünmedi.

Hatayı Arda, [#38’in incelemesinde](https://github.com/ERDMRT/StageUp/pull/38) Türkçe örneklerle deneyerek buldu. Karşılaştırmayı uyum skorunun da kullandığı ortak bir `fold_text` fonksiyonuna taşıdık ve Türkçe örnekleri teste ekledik. Çıkardığımız ders: Türkçe metin işleyen kod, Türkçe harflerle de test edilmeli.

### Hasan — Yanlış hata kodunun ekip testiyle yakalanması

Claude Code’un yazdığı `POST /api/analyses` ucunun ilk hali, LLM ayarları eksikken geçersiz istek gövdesine `422` yerine `503` dönüyordu. Aynı anda yazdığı 17 test bunu yakalamadı ve hepsi geçti. Hatayı, Arda’nın bu uç eklenince devreye girecek şekilde önceden yazdığı istek sınırı testi buldu.

Testi değiştirmek yerine kodu düzelttik: LLM ayarı artık istek doğrulandıktan sonra, analiz sırasında kontrol ediliyor. Çıkardığımız ders: YZ’nin kendi koduna yazdığı testler aynı kör noktayı taşıyabilir; başkasının yazdığı test bu yüzden değerli.

### Arda — Tamamlanmamış kriterin tamamlandı diye işaretlenmesi

K1-06'da `/analyses` ucu henüz olmadığı için istek sınırı kriteri açık kalmalıydı. Claude Code, #27'deki kutuları işaretleyen bir betiğe bu satırı atlamasını söyledi, ama Git Bash `/analyses` metnini bir Windows dosya yoluna çevirdi. Atlama çalışmadı ve tamamlanmamış kriter tamamlandı olarak işaretlendi.

Hata, betikten sonra issue'nun son hali yeniden okununca ortaya çıktı. Kutu geri alındı ve eksik kısım PR açıklamasına yazıldı. Ayrıca `/analyses` ucu istek sınırı olmadan eklenirse kırılacak bir test kondu. Çıkardığımız ders: YZ'nin "yaptım" demesi yetmez, değiştirdiği yerin son hali kontrol edilmeli.

### Erdem — Hiç çalışmayan CI dosyası

K4-03’te Claude Code’un yazdığı ilk `ci.yml` geçersizdi. Arayüz klasörü henüz yokken arayüz kontrolünü atlamak istemiş, ama `hashFiles()` fonksiyonunu GitHub’ın izin vermediği bir yerde kullanmıştı. [İlk koşu](https://github.com/ERDMRT/StageUp/actions/runs/49160603449) hiçbir testi başlatmadan kırmızı oldu.

Birkaç dakika sonra kontrol, GitHub’ın izin verdiği yere taşındı. [Sonraki koşuda](https://github.com/ERDMRT/StageUp/actions/runs/49160871349) backend, frontend ve Docker kontrolleri geçti. Çıkardığım ders: YZ’nin yazdığı ayar dosyası, gerçekten çalıştığı görülmeden doğru sayılmamalı.

### Mücahit — Node 26 `localStorage` çakışması ve MUI `<Select>` uyarısı

K5-02'de üretilen ilk Vitest/jsdom test kurulumu, yereldeki Node 26 ortamında `localStorage` değerinin `--localstorage-file` verilmediği için `undefined` olarak gölgelenmesi yüzünden 11 testin tamamında `Cannot read properties of undefined (reading 'clear')` hatasıyla kırıldı. Ayrıca K5-04'te `?applicationId=10` URL parametresiyle açılan ilan analizi ekranında başvurular henüz yüklenmeden MUI `<Select>` bileşeni geçici out-of-range uyarısı üretti.

Her iki durum da yerel test çıktıları satır satır okunarak yakalandı. `src/frontend/src/test/setup.ts` dosyasına yalnızca `window.localStorage` eksik olduğunda devreye giren bellek-içi `Storage` yedeği eklendi (Node 20 CI davranışını etkilemeden), `JobAnalysisPage.tsx` içinde ise `<Select>` değeri yüklü liste üzerinden türetilen `selectValue` ile sınırlandı. Düzeltmelerden sonra `lint`, `test` (20/20) ve `build` sıfır uyarıyla geçti. Çıkardığım ders: YZ'nin ürettiği test ve arayüz kodu yerel konsol uyarıları temizlenene kadar gerçekten çalıştırılarak doğrulanmalı.

### Hüseyin — Kendi kendini bekleten ajan

Claude Code'un kurduğu ilk ajan yalnızca bilgisayarımda commit atıyor, GitHub'a göndermiyordu. K3-03, K3-04 ve K3-05 ise K3-02'nin birleşmesine bağlıydı. Yani ajan K3-02'yi bitirince duracak ve beni bekleyecekti.

Sorun, "Ben olmadan işlerine devam edemiyor mu?" diye sorunca ortaya çıktı. Ajana kendi kartlarını gönderme ve PR açma izni verdim, birleştirmeyi yasak bıraktım. Çıkardığım ders: YZ'nin kurduğu otomasyonun yalnızca ilk adımına değil, sonraki adımlara geçip geçemediğine de bakılmalı.
