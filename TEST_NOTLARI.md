# Test Notları

Bu dosyada T1–T10 test senaryolarının amacı, girdisi, beklenen sonucu, gerçekleşen sonucu ve kararı paragraf biçiminde kaydedilir.

## T1 — Veri yokken tüm kayıtları listeleme

**Amaç:** Yeni veya boş bir test veritabanında kayıt olmadığında liste endpointinin doğru boş liste yanıtını vermesini doğrulamak.

**Girdi:** Ayrı test veritabanıyla `GET /api/araclar` isteği gönderildi.

**Beklenen sonuç:** Durum kodu 200 olmalı, yanıt JSON olmalı ve gövde boş dizi `[]` olmalıdır.

**Gerçekleşen:** `test_t01_bos_veri_get_200_ve_array` testinde durum kodu 200, yanıt JSON ve gövde `[]` olarak doğrulandı.

**Karar:** Geçti.

## T2 — Geçerli kayıt oluşturma

**Amaç:** Geçerli JSON gövdesiyle POST isteği gönderildiğinde yeni kaydın oluşturulmasını, id üretimini ve Location başlığının doğru yol göstermesini doğrulamak.

**Girdi:** `POST /api/araclar` isteğine `{"baslik":"İstanbul Siber","yazar":"Ali","yayin_yili":2026}` JSON gövdesi gönderildi.

**Beklenen sonuç:** Durum kodu 201 olmalı, yanıt JSON olmalı, id 1 olmalı, baslik “İstanbul Siber”, yazar “Ali”, yayin_yili 2026 olmalı ve Location başlığı `/api/araclar/1` olmalıdır.

**Gerçekleşen:** `test_t02_gecerli_post_201_id_ve_kayit` testinde 201, id 1, beklenen alan değerleri ve Location `/api/araclar/1` doğrulandı.

**Karar:** Geçti.

## T3 — Başlık olmadan kayıt oluşturma

**Amaç:** Zorunlu baslik alanı eksik olduğunda POST isteğinin 400 hata yanıtıyla reddedilmesini doğrulamak.

**Girdi:** `POST /api/araclar` isteğine `{"yazar":"Ali"}` JSON gövdesi gönderildi.

**Beklenen sonuç:** Durum kodu 400 olmalı, yanıt JSON olmalı, gövde `{"hata":"..."}` biçiminde olmalı ve hata metninde baslik alanı belirtilmelidir.

**Gerçekleşen:** `test_t03_baslik_olmayan_post_400_json_hata` testinde 400, JSON hata gövdesi ve hata metninde “baslik” doğrulandı.

**Karar:** Geçti.

## T4 — Olmayan id'yi getirme

**Amaç:** Veritabanında bulunmayan id için tek kayıt endpointinin JSON 404 hatası vermesini doğrulamak.

**Girdi:** `GET /api/araclar/9999` isteği gönderildi.

**Beklenen sonuç:** Durum kodu 404 olmalı ve yanıt `{"hata":"..."}` biçiminde JSON olmalıdır.

**Gerçekleşen:** `test_t04_get_9999_404_json_hata` testinde 404 ve JSON hata gövdesi doğrulandı.

**Karar:** Geçti.

## T5 — PUT ile yazar değiştirme

**Amaç:** Tam PUT güncellemesinin yazar alanını değiştirmesini ve değişikliğin sonraki GET isteğinde görünür olduğunu doğrulamak.

**Girdi:** Önce geçerli POST ile kayıt oluşturuldu. Sonra `PUT /api/araclar/<id>` isteğine baslik, yazar “Veli” ve yayin_yili içeren JSON gövdesi gönderildi. Ardından aynı id ile GET isteği gönderildi.

**Beklenen sonuç:** PUT durumu 200 ve yanıt yazar “Veli” olmalıdır. Sonraki GET durumu 200 olmalı ve yazar yine “Veli” olmalıdır.

**Gerçekleşen:** `test_t05_put_yazar_degistir_get_200_degisim_gorulur` testinde PUT 200, yanıt yazar “Veli” ve sonraki GET 200 ile yazar “Veli” doğrulandı.

**Karar:** Geçti.

## T6 — Kayıt silme ve silinen kaydı getirme

**Amaç:** DELETE isteğinin kaydı silmesini, 204 gövdesiz yanıt vermesini ve silinen kaydın sonraki GET isteğinde 404 dönmesini doğrulamak.

**Girdi:** Önce geçerli POST ile kayıt oluşturuldu. Sonra `DELETE /api/araclar/<id>` isteği gönderildi. Ardından aynı id ile GET isteği gönderildi.

**Beklenen sonuç:** DELETE durumu 204 olmalı ve gövde boş olmalıdır. Sonraki GET durumu 404 olmalı ve JSON hata gövdesi dönmelidir.

**Gerçekleşen:** `test_t06_delete_204_sonra_get_404` testinde DELETE 204, gövde `b""` ve sonraki GET 404 JSON hata doğrulandı.

**Karar:** Geçti.

## T7 — Karışık harfli başlık araması

**Amaç:** q parametresinin yalnızca baslik alanında büyük/küçük harf duyarsız ve Türkçe sadeleme destekli arama yapmasını doğrulamak.

**Girdi:** “İstanbul Siber” ve “Linux Güvenliği” başlıklı iki kayıt oluşturuldu. `GET /api/araclar?q=iStAnBuL` isteği gönderildi.

**Beklenen sonuç:** Durum kodu 200 olmalı, yanıt JSON dizi olmalı ve yalnızca “İstanbul Siber” kaydı döndürülmelidir.

**Gerçekleşen:** `test_t07_q_karisik_harfli_baslik_parcası_yalnizca_eslesen` testinde 200 ve dönen tek kaydın “İstanbul Siber” olduğu doğrulandı.

**Karar:** Geçti.

## T8 — Aynı veritabanıyla ikinci uygulama örneği

**Amaç:** Aynı veritabanı dosyasıyla ikinci Flask uygulama örneği oluşturulduğunda önceki kaydın kalıcı olarak korunmasını doğrulamak.

**Girdi:** Fixture test veritabanına geçerli POST ile kayıt oluşturuldu. Aynı `DATABASE` yolu kullanılarak ikinci `create_app(db_yolu)` örneği oluşturuldu ve kayıt id ile GET edildi.

**Beklenen sonuç:** İkinci uygulama örneğinden GET durumu 200 olmalı ve baslik “İstanbul Siber” olmalıdır.

**Gerçekleşen:** `test_t08_ayni_veritabaniyla_ikinci_app_kayitlari_korur` testinde ikinci uygulama örneğinden GET 200, JSON ve baslik “İstanbul Siber” doğrulandı.

**Karar:** Geçti.

## T9 — Bozuk JSON ile POST

**Amaç:** Content-Type application/json olsa da gövde bozuk JSON olduğunda isteğin 400 JSON hata ile reddedilmesini doğrulamak.

**Girdi:** `POST /api/araclar` isteğine `Content-Type: application/json` ve gövde `{` gönderildi.

**Beklenen sonuç:** Durum kodu 400 olmalı, yanıt JSON olmalı, gövde `{"hata":"..."}` biçiminde olmalı ve hata metninde JSON belirtilmelidir.

**Gerçekleşen:** `test_t09_bozuk_json_post_400_json_hata` testinde 400, JSON hata gövdesi ve hata metninde “JSON” doğrulandı.

**Karar:** Geçti.

## T10 — API tanıtım endpointi

**Amaç:** Kök endpointin API adını, açıklamasını ve endpoint listesini doğru biçimde döndürmesini doğrulamak.

**Girdi:** `GET /` isteği gönderildi.

**Beklenen sonuç:** Durum kodu 200 olmalı, yanıt JSON olmalı, api değeri “Açık Kaynak Siber Nöbet API” olmalı, endpointler bir dizi olmalı ve GET /, POST /api/araclar, DELETE /api/araclar/<int:id> girişleri bulunmalıdır.

**Gerçekleşen:** `test_t10_get_root_200_api_adi_ve_endpoint_listesi` testinde 200, JSON, API adı ve beklenen endpoint girişleri doğrulandı.

**Karar:** Geçti.

## Ek Testler

**Amaç:** T1–T10 kapsamının dışında kalan doğrulama ve hata davranışlarını da denetlemek.

**Girdi:** Boş yazar, 201 karakterlik baslik, true/false/string/float/1449/mevcut yıldan büyük yayin_yili, olmayan id'ye PUT/DELETE, boş q, dizi gövdesi, boş gövde, JSON olmayan Content-Type ve POST / yöntemi girdileri kullanıldı.

**Beklenen sonuç:** Geçersiz girdiler 400 JSON hata, olmayan id PUT/DELETE 404 JSON hata, boş q tüm kayıtları döndürmeli, 405 isteği JSON 405 hata döndürmelidir.

**Gerçekleşen:** Ek testler `test_bos_yazar`, `test_201_karakterlik_baslik`, `test_gecersiz_yayin_yili`, `test_olmayan_idye_put`, `test_olmayan_idye_delete`, `test_bos_q`, `test_dizi_govdesi`, `test_bos_govde`, `test_json_olmayan_content_type` ve `test_405` içinde doğrulandı.

**Karar:** Ek testler geçti.

## Pytest Çıktı Özeti

**Amaç:** Tüm T1–T10 testleri ile ek testlerin aynı çalıştırmada geçtiğini göstermek.

**Girdi:** Proje kök dizininde `pytest -v` komutu çalıştırıldı.

**Beklenen sonuç:** Tüm testler geçmeli ve başarısız test olmamalıdır.

**Gerçekleşen:** Denetim sonrası çalıştırmada `25 passed in 0.37s` sonucu elde edildi.

**Karar:** Pytest suite'i geçti.

