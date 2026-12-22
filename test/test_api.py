from fastapi.testclient import TestClient

from script.api import app

cliente = TestClient(app)

def test_listar_ofertas_rechaza_intervalo_invertido():
    respuesta = cliente.get(
        "/ofertas",
        params={"desde": "2026-12-14", "hasta": "2026-12-12"}
    )

    assert respuesta.status_code == 400
    assert"anterior o igual" in respuesta.json()["detail"]
