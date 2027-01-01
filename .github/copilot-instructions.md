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
