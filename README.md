# Açık Kaynak Siber Nöbet API

Bu proje, açık kaynak siber güvenlik araçlarının kaydını tutan küçük bir REST API'dir. Savunma nöbetindeki öğrenciler ve sistem sorumluları, araçların başlık, yazar ve yayın yılı bilgilerini kayıt altına alabilir, listeleyebilir, arayabilir, güncelleyebilir ve silebilir.

## Hedef kullanıcı

- Savunma nöbetindeki öğrenciler
- Sistem sorumluları
- Açık kaynak siber güvenlik araçlarını düzenli biçimde takip etmek isteyen ekipler

## Teknoloji seçimi

- **Flask:** Hafif, anlaşılır ve Python ile REST API geliştirmek için uygun bir web çatısıdır. Route, JSON yanıt ve hata yönetimi için gerekli araçları sağlar.
- **SQLite (sqlite3):** Kurulum gerektirmeyen dosya tabanlı bir veritabanıdır. Bu proje için küçük veri hacmi, kalıcı kayıt ve basit kurulum gereksinimleriyle uyumludur.

## Kurulum

Python 3.11 veya üzeri kurulu olmalıdır.

```bash
pip install -r requirements.txt
```

## Çalıştırma

```bash
python app.py
```

API varsayılan olarak `127.0.0.1:5000` adresinde çalışır. Varsayılan veritabanı `data/api.db` dosyasıdır.

## Test

```bash
pytest -v
```

Testler `tests/` klasöründe bulunur ve her test için `tmp_path` altında ayrı test veritabanı kullanır. Testler `data/api.db` dosyasına dokunmaz.

## Endpointler

| Yöntem | Yol | Açıklama | Başarı | Hata |
|---|---|---|---|---|
| GET | `/` | API tanıtımı ve endpoint listesi | 200 | 500 |
| GET | `/api/araclar` | Tüm kayıtları listeler; `?q=` ile başlıkta arama yapar | 200 | 500 |
| GET | `/api/araclar/<id>` | Tek kayıt getirir | 200 | 404, 500 |
| POST | `/api/araclar` | Yeni kayıt oluşturur | 201 | 400, 500 |
| PUT | `/api/araclar/<id>` | Kayıt için tam güncelleme yapar | 200 | 400, 404, 500 |
| DELETE | `/api/araclar/<id>` | Kayıt siler | 204 | 404, 500 |

Hatalar `{"hata": "açıklama"}` biçiminde döner. `204` yanıtının gövdesi boştur.
Yanlış yöntem isteği için 405 hata yanıtı JSON biçimindedir.

## Şema

`schema.sql` dosyasında `arac` tablosu tanımlıdır:

```sql
CREATE TABLE IF NOT EXISTS arac (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    baslik TEXT NOT NULL,
    yazar TEXT NOT NULL,
    yayin_yili INTEGER,
    olusturma TEXT DEFAULT CURRENT_TIMESTAMP
);
```

## Alan kuralları

- `id`: SQLite tarafından otomatik üretilen tam sayı.
- `baslik`: Zorunlu metin, kırpılınca boş olamaz, en fazla 200 karakter.
- `yazar`: Zorunlu metin, kırpılınca boş olamaz.
- `yayin_yili`: İsteğe bağlı tam sayı; `null` kabul edilir. 1450 ile içinde bulunulan yıl arasında olmalıdır.
- `olusturma`: SQLite tarafından varsayılan zaman damgasıyla üretilir.

POST ve PUT ortak doğrulama kullanır. PUT tam güncellemedir: `baslik` ve `yazar` gönderilmelidir; `yayin_yili` gönderilmezse `null` olur. `id` ve `olusturma` değişmez.

Arama yalnızca `baslik` alanında yapılır. `q` kırpılır; boşsa tüm kayıtlar döner. Büyük/küçük harf duyarsız arama için SQLite'a Türkçe sadeleme fonksiyonu tanıtılır.

## Örnek curl istekleri

Yeni kayıt:

```bash
curl -X POST http://127.0.0.1:5000/api/araclar ^
  -H "Content-Type: application/json" ^
  -d "{\"baslik\":\"İstanbul Siber\",\"yazar\":\"Ali\",\"yayin_yili\":2026}"
```

Tüm kayıtlar:

```bash
curl http://127.0.0.1:5000/api/araclar
```

Başlıkta arama:

```bash
curl "http://127.0.0.1:5000/api/araclar?q=istanbul"
```

Tek kayıt:

```bash
curl http://127.0.0.1:5000/api/araclar/1
```

Tam güncelleme:

```bash
curl -X PUT http://127.0.0.1:5000/api/araclar/1 ^
  -H "Content-Type: application/json" ^
  -d "{\"baslik\":\"İstanbul Siber\",\"yazar\":\"Veli\",\"yayin_yili\":2026}"
```

Silme:

```bash
curl -X DELETE http://127.0.0.1:5000/api/araclar/1
```

GitHub bağlantısı: https://github.com/sumeyyetvkc