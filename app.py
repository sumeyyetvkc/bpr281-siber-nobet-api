from datetime import datetime

from flask import Flask, Response, jsonify, request
from werkzeug.exceptions import BadRequest, HTTPException

from db import DEFAULT_DB_YOLU, close_db, get_db, init_db, sade


SQLITE_TAM_SAYI_MAX = 9223372036854775807


def _hata(mesaj, durum):
    return jsonify({"hata": mesaj}), durum


def _json_govde():
    if not request.is_json:
        raise BadRequest("JSON gövde gereklidir.")
    try:
        veri = request.get_json()
    except BadRequest:
        raise BadRequest("Geçersiz JSON.")
    if not isinstance(veri, dict):
        raise BadRequest("JSON gövdesi nesne olmalıdır.")
    return veri


def dogrula(veri):
    izinli = {"baslik", "yazar", "yayin_yili"}
    bilinmeyen = set(veri) - izinli
    if bilinmeyen:
        raise BadRequest("Bilinmeyen alan: " + ", ".join(sorted(bilinmeyen)))

    for alan in ("baslik", "yazar"):
        if alan not in veri:
            raise BadRequest(f"{alan} alanı zorunludur.")
        deger = veri[alan]
        if not isinstance(deger, str) or not deger.strip():
            raise BadRequest(f"{alan} metin olmalı ve boş olmamalıdır.")

    if len(veri["baslik"]) > 200:
        raise BadRequest("baslik en fazla 200 karakter olabilir.")

    yayin_yili = veri.get("yayin_yili")
    if yayin_yili is not None:
        if isinstance(yayin_yili, bool) or not isinstance(yayin_yili, int):
            raise BadRequest("yayin_yili tam sayı olmalıdır.")
        mevcut_yil = datetime.now().year
        if yayin_yili < 1450 or yayin_yili > mevcut_yil:
            raise BadRequest(f"yayin_yili 1450 ile {mevcut_yil} arasında olmalıdır.")

    return {
        "baslik": veri["baslik"],
        "yazar": veri["yazar"],
        "yayin_yili": yayin_yili,
    }


def _kayit_json(kayit):
    return {
        "id": kayit["id"],
        "baslik": kayit["baslik"],
        "yazar": kayit["yazar"],
        "yayin_yili": kayit["yayin_yili"],
        "olusturma": kayit["olusturma"],
    }


def _id_sinir_asildi(id):
    return id > SQLITE_TAM_SAYI_MAX


def create_app(db_yolu=None):
    app = Flask(__name__)
    app.config["DATABASE"] = str(db_yolu or DEFAULT_DB_YOLU)
    app.json.ensure_ascii = False

    @app.teardown_request
    def _kapati(_error=None):
        close_db(_error)

    @app.errorhandler(BadRequest)
    def _bozuk_istek(hata):
        mesaj = hata.description or "Geçersiz istek."
        return _hata(mesaj, 400)

    @app.errorhandler(404)
    def _bulunamadi(_error):
        return _hata("Kaynak bulunamadı.", 404)

    @app.errorhandler(405)
    def _yontem_izinli_degil(_error):
        return _hata("Yöntem bu kaynak için izinli değil.", 405)

    @app.errorhandler(Exception)
    def _beklenmeyen_hata(hata):
        if isinstance(hata, HTTPException):
            code = hata.code or 500
            if code == 500:
                return _hata("Beklenmeyen sunucu hatası.", 500)
            return _hata(hata.description or "HTTP hatası.", code)
        app.logger.exception("Beklenmeyen hata")
        return _hata("Beklenmeyen sunucu hatası.", 500)

    @app.get("/")
    def ana_sayfa():
        return jsonify(
            {
                "api": "Açık Kaynak Siber Nöbet API",
                "aciklama": "Açık kaynak siber güvenlik araçlarının kaydını tutar.",
                "endpointler": [
                    {"yontem": "GET", "yol": "/"},
                    {"yontem": "GET", "yol": "/api/araclar"},
                    {"yontem": "GET", "yol": "/api/araclar/<int:id>"},
                    {"yontem": "POST", "yol": "/api/araclar"},
                    {"yontem": "PUT", "yol": "/api/araclar/<int:id>"},
                    {"yontem": "DELETE", "yol": "/api/araclar/<int:id>"},
                ],
            }
        )

    @app.get("/api/araclar")
    def araclari_listele():
        db = get_db()
        q = request.args.get("q", "").strip()
        if q:
            kayitlar = db.execute(
                "SELECT * FROM arac "
                "WHERE instr(sade(baslik), sade(?)) > 0 "
                "ORDER BY id",
                (q,),
            ).fetchall()
        else:
            kayitlar = db.execute("SELECT * FROM arac ORDER BY id").fetchall()
        return jsonify([_kayit_json(kayit) for kayit in kayitlar])

    @app.get("/api/araclar/<int:id>")
    def araci_getir(id):
        if _id_sinir_asildi(id):
            return _hata("Kayıt bulunamadı.", 404)
        kayit = get_db().execute("SELECT * FROM arac WHERE id = ?", (id,)).fetchone()
        if kayit is None:
            return _hata("Kayıt bulunamadı.", 404)
        return jsonify(_kayit_json(kayit))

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

    @app.put("/api/araclar/<int:id>")
    def araci_guncelle(id):
        if _id_sinir_asildi(id):
            return _hata("Kayıt bulunamadı.", 404)
        veri = dogrula(_json_govde())
        db = get_db()
        mevcut = db.execute("SELECT id FROM arac WHERE id = ?", (id,)).fetchone()
        if mevcut is None:
            return _hata("Kayıt bulunamadı.", 404)
        db.execute(
            "UPDATE arac SET baslik = ?, yazar = ?, yayin_yili = ? WHERE id = ?",
            (veri["baslik"], veri["yazar"], veri["yayin_yili"], id),
        )
        db.commit()
        kayit = db.execute("SELECT * FROM arac WHERE id = ?", (id,)).fetchone()
        return jsonify(_kayit_json(kayit))

    @app.delete("/api/araclar/<int:id>")
    def araci_sil(id):
        if _id_sinir_asildi(id):
            return _hata("Kayıt bulunamadı.", 404)
        db = get_db()
        cursor = db.execute("DELETE FROM arac WHERE id = ?", (id,))
        if cursor.rowcount == 0:
            return _hata("Kayıt bulunamadı.", 404)
        db.commit()
        return Response(status=204, content_type="application/json")

    with app.app_context():
        init_db()
        close_db()

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000, debug=False)