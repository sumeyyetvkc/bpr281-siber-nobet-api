# Yapay Zeka Notları

Bu dosya, proje geliştirme sırasında kullanılan yapay zekâ istemlerini ve kararları kayıt altına almak için şablondur. Tarih, kabul/reddetme/değiştirme kararı, gerekçe ve kod açıklaması alanları gerçek çalışma kaydıyla doldurulmalıdır.

## 1. Plan ve endpoint tasarımı

- **Tarih:** 
- **Araç:** 
- **Amaç:** Plan oluşturmak ve endpoint tasarımını kurallarla hizalamak.
- **Promptun tam metni:**

```text
BPR281 Python Programlama final projesini yapıyorum: "Python ile REST API Geliştirme". Konu: "Açık Kaynak Siber Nöbet". API, açık kaynak siber güvenlik araçlarının kaydını tutar ve savunma nöbetindeki öğrenci ve sistem sorumlularına hizmet eder. Aşağıdaki kuralların TAMAMINI .github/copilot-instructions.md dosyasına aynen kaydet. Bu adımda yalnızca kural dosyasını, boş dosya iskeletini ve PLAN.md'yi oluştur. Git veya commit komutu verme; screenshots/ içine yalnızca .gitkeep koy.

TEKNİK: Python 3.11+, Flask, SQLite (sqlite3), pytest; testler tests/ klasöründe ve gerçek veriden ayrı test veritabanıyla. Bağımlılıklar requirements.txt içinde. Kimlik doğrulama, dış servis, arayüz yok. Repoda API anahtarı, şifre, .env, gerçek kullanıcı verisi yok.

DOSYALAR: app.py (uygulama ve rotalar), db.py (bağlantı ve şema), schema.sql, requirements.txt, pytest.ini, tests/, screenshots/, README.md, AI_NOTLARI.md, TEST_NOTLARI.md, .gitignore

KAYNAK: arac tablosu: id INTEGER PRIMARY KEY AUTOINCREMENT; baslik TEXT NOT NULL (zorunlu, en fazla 200 karakter); yazar TEXT NOT NULL (zorunlu); yayin_yili INTEGER (isteğe bağlı, 1450 ile içinde bulunulan yıl arasında); olusturma TEXT DEFAULT CURRENT_TIMESTAMP.

ENDPOINTLER
- GET / : API tanıtımı ve endpoint listesi (200)
- GET /api/araclar : tüm kayıtlar, ?q= ile başlıkta arama (200)
- GET /api/araclar/<id> : tek kayıt (200, 404)
- POST /api/araclar : yeni kayıt (201, 400)
- PUT /api/araclar/<id> : güncelleme (200, 400, 404)
- DELETE /api/araclar/<id> : silme (204, 404)

KURALLAR: İstek ve yanıt gövdeleri JSON, Content-Type application/json (204 gövdesiz). Hatalar {"hata": "açıklama"} biçiminde. Bozuk JSON, eksik ya da hatalı alan 400. Olmayan id 404. Arama büyük/küçük harf duyarsız, q boşsa tüm kayıtlar. Liste yanıtı dizi (array).

TESTLER: T1 veri yokken GET: 200 ve []. T2 geçerli POST: 201, id ve kayıt. T3 baslik olmadan POST: 400 JSON hata. T4 GET id 9999: 404. T5 PUT ile yazar değiştir, GET: 200 ve değişiklik görünür. T6 DELETE 204, sonra GET 404. T7 ?q= karışık harfli başlık parçası: yalnızca eşleşenler. T8 sunucu yeniden başlatılınca kayıtlar korunur. T9 bozuk JSON POST: 400. T10 GET / : 200, API adı ve endpoint listesi.

RUBRİK (100): 1) Endpoint ve REST kuralları 15: doğru yöntem, durum kodu, kaynak odaklı yollar. 2) CRUD ve iş mantığı 20: tam CRUD, doğru arama, güncelleme tutarlılığı bozmaz. 3) Doğrulama ve hata 15: tüm hatalar JSON, beklenmeyen hatalar kontrollü. 4) Veritabanı 10: belgeli şema, bağlantılar kapanır, kalıcılık, ayrı test DB. 5) Test ve kod kalitesi 15: en az 10 pytest testi, hepsi geçer, README'de test adımı, anlamlı isimler, işlevlere bölünmüş kod. 6) Yapay zekâ kullanımı 15: en az 5 prompt tam metin, gerekçeler, öğrencinin kendi sözleriyle iki kod açıklaması. 7) Rapor, GitHub, sürüm 10: en az 5 anlamlı commit (öğrenci elle atar), açıklamalı ekran görüntüleri (öğrenci alır).
```

- **Yanıtın özeti:** Kurallar aynen kaydedildi; boş iskelet ve PLAN oluşturuldu.
- **Kabul/reddetme/değiştirme kararı:** Kabul edildi.
- **Gerekçe:** Sonraki geliştirme adımlarını tek kurallar dosyasına ve planlı iskelete dayandırmak gerekiyordu.

## 2. Veritabanı

- **Tarih:** 
- **Araç:** 
- **Amaç:** SQLite şemasını, bağlantı yaşam döngüsünü ve varsayılan veritabanı yolunu uygulamak.
- **Promptun tam metni:**

```text
.github/copilot-instructions.md kurallarına uyarak schema.sql, db.py, app.py ve requirements.txt dosyalarını yaz. Commit veya git komutu verme.

- schema.sql: arac(id INTEGER PRIMARY KEY AUTOINCREMENT, baslik TEXT NOT NULL, yazar TEXT NOT NULL, yayin_yili INTEGER, olusturma TEXT DEFAULT CURRENT_TIMESTAMP), IF NOT EXISTS.
- db.py: istek başına bağlantı (flask.g), istek sonunda kapatma, şema kurma, varsayılan yol data/api.db (klasör yoksa oluştur). Örnek veri EKLEME: veritabanı boş başlamalı.
- app.py: create_app(db_yolu=None) fabrikası. Endpointler: GET / (API adı "Açık Kaynak Siber Nöbet API", açıklama, yöntem+yol listesi), GET /api/araclar (?q=), GET/PUT/DELETE /api/araclar/<int:id>, POST /api/araclar. Durum kodları 200, 201 (Location başlığıyla), 204, 400, 404.
- Arama yalnızca baslik alanında: q kırpılır, boşsa hepsi döner. Türkçe harf sorununu önlemek için İ, I, ı harflerini i yapıp casefold uygulayan bir sade() işlevini SQLite'a create_function ile tanıt ve WHERE instr(sade(baslik), sade(?)) > 0 kullan.
- PUT tam güncellemedir: baslik ve yazar zorunlu, yayin_yili gönderilmezse null olur; id ve olusturma değişmez.
- Tüm sorgular parametreli, yanıtlar JSON, Türkçe karakterler okunur (app.json.ensure_ascii = False).
- python app.py 127.0.0.1:5000'de debug kapalı çalışsın.
- requirements.txt: flask>=3.0,<4 ve pytest>=8
```

- **Yanıtın özeti:** schema, DB bağlantı yaşam döngüsü, app factory, endpointler, arama ve requirements uygulandı.
- **Kabul/reddetme/değiştirme kararı:** Kabul edildi; sade() işlevi db.py içinde tutuldu.
- **Gerekçe:** SQLite create_function bağlantı başına tanımlanmalıydı; bu nedenle sade() db.py içinde bağlantı oluşturulurken kaydedildi.

## 3. Doğrulama ve hata yönetimi

- **Tarih:** 
- **Araç:** 
- **Amaç:** Ortak doğrulama işlevi ve kontrollü JSON hata yönetimi oluşturmak.
- **Promptun tam metni:**

```text
.github/copilot-instructions.md kurallarına uyarak doğrulama ve hata yönetimini tamamla. Commit veya git komutu verme.

POST ve PUT için ortak bir dogrula(veri) işlevi yaz. Şunlar 400 ve {"hata": "..."} döndürsün: bozuk JSON; boş gövde; Content-Type JSON değil; gövde nesne değil (dizi, sayı, metin); baslik veya yazar eksik, metin değil ya da kırpılınca boş; baslik 200 karakterden uzun; yayin_yili tam sayı değil (true/false, "1998", 1998.5 reddedilir; null kabul); yayin_yili 1450'den küçük ya da içinde bulunulan yıldan büyük (yılı datetime ile hesapla). 404, 405 ve beklenmeyen 500 hataları da JSON dönsün, 500'de iç ayrıntı sızdırma. SQLite tam sayı sınırını aşan id 404 döndürsün. Geçersiz bir PUT mevcut kaydı değiştirmesin.
```

- **Yanıtın özeti:** Ortak dogrula(), JSON gövde kontrolleri, 404/405/500 JSON handler'ları ve SQLite id sınırı kontrolü uygulandı.
- **Kabul/reddetme/değiştirme kararı:** Kabul edildi; 404/405 handler parametre gölgelemesi sonradan düzeltildi.
- **Gerekçe:** Hata yanıtları JSON biçiminde kalmalı ve beklenmeyen 500 ayrıntısı dışarı sızmamalıydı.

## 4. Testler

- **Tarih:** 
- **Araç:** 
- **Amaç:** Ayrı test veritabanıyla T1–T10 ve ek edge-case testlerini yazmak.
- **Promptun tam metni:**

```text
.github/copilot-instructions.md kurallarına uyarak testleri yaz. Commit veya git komutu verme.

tests/conftest.py: her test için tmp_path altında ayrı test veritabanı kullanan client fixture'ı (data/api.db'ye asla dokunma). pytest.ini: pythonpath = . ve testpaths = tests. tests/test_api.py: T1–T10'un her biri adında numarası geçen bir test olsun (test_t01_... test_t10_...). T8'de aynı veritabanı dosyasıyla ikinci bir uygulama örneği oluşturup kayıtların korunduğunu doğrula. Ek testler: boş yazar, 201 karakterlik baslik, geçersiz yayin_yili değerleri, olmayan id'ye PUT ve DELETE, boş q, dizi gövdesi, 405. Her testte durum kodunu ve JSON içeriğini doğrula. Sonra pytest -v çalıştır; hepsi geçene kadar hatayı uygulamada düzelt, testi gevşetme.
```

- **Yanıtın özeti:** Ayrı tmp_path DB fixture'ı, pytest.ini, T1–T10 ve ek edge-case testleri yazıldı; 25 test geçti.
- **Kabul/reddetme/değiştirme kararı:** Kabul edildi.
- **Gerekçe:** Gerçek veri DB'sinden bağımsız, tekrar üretilebilir testler ve T1–T10 kapsaması gerekiyordu.

## 5. Hata ayıklama / son denetim

- **Tarih:** 2027-01-01
- **Araç:** 
- **Amaç:** Hata ayıklama ve son denetim için gerçek prompt kaydını eklemek.
- **Promptun tam metni:**

```text
Projeyi .github/copilot-instructions.md dosyasındaki her kurala, T1–T10'a ve rubriğe göre denetle. Her madde için "uyuyor / uymuyor" ve kanıt yaz, uymayanları düzelt. pytest -v çalıştır ve sonucu göster. data/api.db silinince uygulamanın sıfırdan açıldığını doğrula. Commit veya git komutu verme, screenshots/ klasörüne dokunma.
```

- **Yanıtın özeti:** Kurallar, T1–T10 ve rubrik maddeleri kanıtlarla denetlendi; uymayan belgeler ve .gitignore düzeltildi.
- **Kabul/reddetme/değiştirme kararı:** Kabul edildi.
- **Gerekçe:** Projenin teslim öncesi bütün kurallarla, testlerle ve rubrik maddeleriyle uyumunu kanıtlamak gerekiyordu.

## Kod açıklaması 1: POST route fonksiyonu

- **Dosya:** `app.py`
- **Gerçek kod parçası:**

```python
@app.post("/api/araclar")
def arac_ekle():
    veri = dogrula(_json_govde())
    db = get_db()
    cursor = db.execute(
        "INSERT INTO arac (baslik, yazar, yayin_yili) VALUES (?, ?, ?)",
        (veri["baslik"], veri["yazar"], veri["yayin_yili"]),
    )
    db.commit()
    kayit = db.execute("SELECT * FROM arac WHERE id = ?", (cursor.lastrowid,)).fetchone()
    response = jsonify(_kayit_json(kayit))
    response.status_code = 201
    response.headers["Location"] = f"/api/araclar/{cursor.lastrowid}"
    return response
```

- **Açıklama:** Bu fonksiyon POST isteğiyle gelen yeni arac kaydını oluşturur. Önce `_json_govde()` ile isteğin JSON nesne olup olmadığını kontrol eder, sonra `dogrula()` ile baslik, yazar ve yayin_yili alanlarını denetler. Daha sonra `get_db()` üzerinden bağlantıyı alır ve parametreli INSERT sorgusuyla kaydı ekler. `db.commit()` kaydı kalıcı hale getirir. Son olarak eklenen id ile kayıt tekrar sorgulanır, JSON yanıtı oluşturulur, durum kodu 201 yapılır ve Location başlığına yeni kaydın yolu yazılır.

## Kod açıklaması 2: Yayın yılı doğrulama koşulu

- **Dosya:** `app.py`
- **Gerçek kod parçası:**

```python
if isinstance(yayin_yili, bool) or not isinstance(yayin_yili, int):
    raise BadRequest("yayin_yili tam sayı olmalıdır.")
```

- **Açıklama:** Bu koşul yayin_yili değerinin gerçek bir Python tam sayısı olup olmadığını kontrol eder. Python’da `True` ve `False` de `int` sınıfından türediği için sadece `isinstance(yayin_yili, int)` kontrolü boole değerleri kabul ederdi. `isinstance(yayin_yili, bool)` kısmı bunu engeller. `not isinstance(yayin_yili, int)` ise `"1998"` gibi metinleri ve `1998.5` gibi ondalıklı sayıları reddeder. Koşul doğruysa BadRequest hatası oluşturulur; böylece sadece tam sayı veya null değere izin verilmiş olur.