from datetime import datetime

import pytest

from app import create_app


def _post(client, baslik="İstanbul Siber", yazar="Ali", yayin_yili=2026):
    return client.post(
        "/api/araclar",
        json={"baslik": baslik, "yazar": yazar, "yayin_yili": yayin_yili},
    )


def _hata_json(response, status=400):
    assert response.status_code == status
    assert response.is_json
    assert set(response.get_json()) == {"hata"}
    assert isinstance(response.get_json()["hata"], str)
    assert response.get_json()["hata"]


def test_t01_bos_veri_get_200_ve_array(client):
    response = client.get("/api/araclar")
    assert response.status_code == 200
    assert response.is_json
    assert response.get_json() == []


def test_t02_gecerli_post_201_id_ve_kayit(client):
    response = _post(client)
    assert response.status_code == 201
    assert response.is_json
    veri = response.get_json()
    assert veri["id"] == 1
    assert veri["baslik"] == "İstanbul Siber"
    assert veri["yazar"] == "Ali"
    assert veri["yayin_yili"] == 2026
    assert response.headers["Location"] == "/api/araclar/1"


def test_t03_baslik_olmayan_post_400_json_hata(client):
    response = client.post("/api/araclar", json={"yazar": "Ali"})
    _hata_json(response)
    assert "baslik" in response.get_json()["hata"]


def test_t04_get_9999_404_json_hata(client):
    response = client.get("/api/araclar/9999")
    _hata_json(response, 404)


def test_t05_put_yazar_degistir_get_200_degisim_gorulur(client):
    post = _post(client)
    id = post.get_json()["id"]
    response = client.put(
        f"/api/araclar/{id}",
        json={"baslik": "İstanbul Siber", "yazar": "Veli", "yayin_yili": 2026},
    )
    assert response.status_code == 200
    assert response.is_json
    assert response.get_json()["yazar"] == "Veli"
    get_response = client.get(f"/api/araclar/{id}")
    assert get_response.status_code == 200
    assert get_response.is_json
    assert get_response.get_json()["yazar"] == "Veli"


def test_t06_delete_204_sonra_get_404(client):
    post = _post(client)
    id = post.get_json()["id"]
    response = client.delete(f"/api/araclar/{id}")
    assert response.status_code == 204
    assert response.data == b""
    get_response = client.get(f"/api/araclar/{id}")
    _hata_json(get_response, 404)


def test_t07_q_karisik_harfli_baslik_parcası_yalnizca_eslesen(client):
    _post(client, baslik="İstanbul Siber", yazar="Ali")
    _post(client, baslik="Linux Güvenliği", yazar="Veli")
    response = client.get("/api/araclar", query_string={"q": "iStAnBuL"})
    assert response.status_code == 200
    assert response.is_json
    veri = response.get_json()
    assert [kayit["baslik"] for kayit in veri] == ["İstanbul Siber"]


def test_t08_ayni_veritabaniyla_ikinci_app_kayitlari_korur(client):
    post = _post(client)
    id = post.get_json()["id"]
    db_yolu = client.application.config["DATABASE"]
    ikinci_app = create_app(db_yolu)
    ikinci_app.config["TESTING"] = True
    with ikinci_app.test_client() as ikinci_client:
        response = ikinci_client.get(f"/api/araclar/{id}")
        assert response.status_code == 200
        assert response.is_json
        assert response.get_json()["baslik"] == "İstanbul Siber"


def test_t09_bozuk_json_post_400_json_hata(client):
    response = client.post(
        "/api/araclar", data="{", content_type="application/json"
    )
    _hata_json(response)
    assert "JSON" in response.get_json()["hata"]


def test_t10_get_root_200_api_adi_ve_endpoint_listesi(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.is_json
    veri = response.get_json()
    assert veri["api"] == "Açık Kaynak Siber Nöbet API"
    assert isinstance(veri["endpointler"], list)
    assert {"yontem": "GET", "yol": "/"} in veri["endpointler"]
    assert {"yontem": "POST", "yol": "/api/araclar"} in veri["endpointler"]
    assert {"yontem": "DELETE", "yol": "/api/araclar/<int:id>"} in veri["endpointler"]


def test_bos_yazar_400_json_hata(client):
    response = client.post(
        "/api/araclar", json={"baslik": "A", "yazar": "   "}
    )
    _hata_json(response)
    assert "yazar" in response.get_json()["hata"]


def test_201_karakterlik_baslik_400_json_hata(client):
    response = client.post(
        "/api/araclar", json={"baslik": "A" * 201, "yazar": "Ali"}
    )
    _hata_json(response)
    assert "200" in response.get_json()["hata"]


@pytest.mark.parametrize(
    "yayin_yili",
    [True, False, "1998", 1998.5, 1449, datetime.now().year + 1],
)
def test_gecersiz_yayin_yili_400_json_hata(client, yayin_yili):
    response = client.post(
        "/api/araclar",
        json={"baslik": "A", "yazar": "Ali", "yayin_yili": yayin_yili},
    )
    _hata_json(response)
    assert "yayin_yili" in response.get_json()["hata"]


def test_olmayan_idye_put_404_json_hata(client):
    response = client.put(
        "/api/araclar/9999",
        json={"baslik": "A", "yazar": "Ali", "yayin_yili": None},
    )
    _hata_json(response, 404)


def test_olmayan_idye_delete_404_json_hata(client):
    response = client.delete("/api/araclar/9999")
    _hata_json(response, 404)


def test_bos_q_tum_kayitlari_doner(client):
    _post(client, baslik="A", yazar="Ali")
    _post(client, baslik="B", yazar="Veli")
    response = client.get("/api/araclar", query_string={"q": "   "})
    assert response.status_code == 200
    assert response.is_json
    assert [kayit["baslik"] for kayit in response.get_json()] == ["A", "B"]


def test_dizi_govdesi_400_json_hata(client):
    response = client.post("/api/araclar", json=["A", "B"])
    _hata_json(response)
    assert "nesne" in response.get_json()["hata"]


def test_bos_govde_400_json_hata(client):
    response = client.post(
        "/api/araclar", data="", content_type="application/json"
    )
    _hata_json(response)
    assert "JSON" in response.get_json()["hata"]


def test_json_olmayan_content_type_400_json_hata(client):
    response = client.post(
        "/api/araclar", data="{}", content_type="text/plain"
    )
    _hata_json(response)
    assert "JSON" in response.get_json()["hata"]


def test_405_405_json_hata(client):
    response = client.post("/")
    _hata_json(response, 405)
