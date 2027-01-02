import json
import pytest

from script import api

from fastapi.testclient import TestClient

from script.api import app

cliente = TestClient(app)

@pytest.fixture
def clasificaciones_simuladas(monkeypatch):
    guardadas = {}

    def leer(enlaces=None):
        if enlaces is None:
            return guardadas

        return {
            enlace: guardadas[enlace]
            for enlace in enlaces
            if enlace in guardadas
        }
    monkeypatch.setattr(api,"leer_clasificaciones_postgres", leer)
    return guardadas 


@pytest.fixture
def oferta_clasificada(clasificaciones_simuladas):
    oferta = {
        "enlace": "https://example.com/1",
        "nombre": "Backend Java",
        "descripcion": "Desarrollo de APIs con Java.",
        "clasificacion": "backend_java",
        "motivo": "Java es un requisito.",
    }
    clasificaciones_simuladas[oferta["enlace"]] = oferta
    return oferta

def test_listar_ofertas_rechaza_intervalo_invertido():
    respuesta = cliente.get(
        "/ofertas",
        params={"desde": "2026-12-14", "hasta": "2026-12-12"}
    )

    assert respuesta.status_code == 400
    assert"anterior o igual" in respuesta.json()["detail"]

def test_listar_ofertas_filtra_java_remoto():
    respuesta = cliente.get(
        "/ofertas",
        params={
            "palabra": "JAVA",
            "modalidad": "remoto",
            "desde": "2026-12-13",
            "hasta": "2026-12-13",
        },
    )

    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert datos["total"] == 1
    assert len(datos["ofertas"]) == 1

    oferta = datos["ofertas"][0]
    assert set(oferta) == {
        "fecha",
        "nombre",
        "descripcion",
        "correo",
        "coincidencias",
        "modalidad",

    }
    assert oferta["nombre"] == "Programador Java"
    assert oferta["modalidad"] == "remoto"

def test_listar_ofertas_devuelve_lista_vacia_sin_coincidencias():
    respuesta = cliente.get(
        "/ofertas",
        params={"palabra": "python", "modalidad": "remoto"}
    )

    assert respuesta.status_code == 200
    assert respuesta.json() == {"total": 0, "ofertas": []}

def test_listar_ofertas_pagina_los_resultados():
    primera = cliente.get("/ofertas", params={"limite": 2, "desplazamiento": 0})
    segunda = cliente.get("/ofertas", params={"limite": 2, "desplazamiento":2})

    assert primera.status_code == 200
    assert segunda.status_code == 200

    pagina_1 = primera.json()
    pagina_2 = segunda.json()

    assert pagina_1["total"] == pagina_2["total"] == 4
    assert [oferta["nombre"] for oferta in pagina_1["ofertas"]] == [
        "Programador Java",
        "Backend remoto",
    ]

    assert [oferta["nombre"] for oferta in pagina_2["ofertas"]] == [
        "Técnico microinformático",
        "Administrador de sistemas",
    ]

def test_filtra_clasificacion_ia_antes_de_paginar(monkeypatch, clasificaciones_simuladas):
   
    oferta_base = {
        "fecha": "2026-12-25",
        "descripcion": "Experiencia con Java",
        "coincidencias": "java",
        "modalidad": "remoto",
    }

    full_stack = {
        **oferta_base,
        "enlace": "https://example.com/1",
        "nombre": "Full-Stack Engineer",
    }
    backend = {
        **oferta_base,
        "enlace": "https://example.com/2",
        "nombre": "Backend Java",
    }

    monkeypatch.setattr(api,"leer_ofertas_jobicy", lambda ruta: [full_stack, backend])
    clasificaciones_simuladas[backend["enlace"]] = {
        **full_stack,
        "clasificacion": "otro_perfil",
        "motivo": "Java figura como un plus.",
    } 

    clasificaciones_simuladas[backend["enlace"]] = {
        **backend,
        "clasificacion": "backend_java",
        "motivo": "El puesto desarrolla servicios en Java"
    }

    respuesta = cliente.get(
        "/ofertas",
        params= {
            "fuente": "jobicy",
            "clasificacion_ia": "backend_java",
        },
    )
 
    assert respuesta.status_code == 200, respuesta.text
    datos = respuesta.json()
    assert datos["total"] == 1
    assert[oferta["nombre"] for oferta in datos["ofertas"]] == ["Backend Java"]

    respuesta = cliente.get(
        "/ofertas",
        params={"fuente": "jobicy", "clasificacion_ia": "dudosa"}, 
    )

    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.json() == {"total": 0, "ofertas": []}

def test_muestra_oferta_pendiente_sin_revelar_etiqueta(
        tmp_path,monkeypatch, oferta_clasificada
):
    monkeypatch.setattr(api, "DATOS", tmp_path / "datos")

    respuesta = cliente.get("/evaluacion/jobicy/pendiente")

    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.json() == {
        "oferta": {
            "enlace": oferta_clasificada["enlace"],
            "nombre": oferta_clasificada["nombre"],
            "descripcion": oferta_clasificada["descripcion"],
        }
    }


def test_guarda_etiqueta_manual_y_retirala_de_pendientes(
        tmp_path, monkeypatch, oferta_clasificada
):
        salidas = tmp_path / "salidas"
        salidas.mkdir()
        monkeypatch.setattr(api, "DATOS", tmp_path / "datos")

        peticion = {
            "enlace": oferta_clasificada["enlace"],
            "etiqueta_manual": "dudosa",
        }
        respuesta = cliente.post("/evaluacion/jobicy/etiquetas", json=peticion)

        assert respuesta.status_code == 200, respuesta.text
        registro = respuesta.json()
        assert registro["etiqueta_manual"] == "dudosa"
        assert registro["etiqueta_gemini"] == "backend_java"

        repetida = cliente.post("/evaluacion/jobicy/etiquetas", json=peticion)
        assert repetida.status_code == 200, repetida.text
        assert repetida.json() == registro

        ruta = salidas / "jobicy_evaluacion.json"
        assert json.loads(ruta.read_text(encoding="utf-8")) == [registro]

        pendiente = cliente.get("/evaluacion/jobicy/pendiente")
        assert pendiente.status_code == 200, pendiente.text
        assert pendiente.json() == {"oferta": None}

def test_listar_ofertas_ordena_por_fecha_antes_de_paginar():
    respuesta = cliente.get(
        "/ofertas",
        params={"orden": "recientes", "limite": 2},
    )

    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert datos["total"] == 4

    assert [oferta["fecha"] for oferta in datos["ofertas"]] == [
        "2026-12-13",
        "2026-12-13",
    ]
