import json
import pytest

from script import clasificar_jobicy

def test_reanuda_clasificacion_despues_de_un_fallo(tmp_path, monkeypatch):
    salidas = tmp_path / "salidas"
    salidas.mkdir()
    monkeypatch.setattr(clasificar_jobicy,"BASE", tmp_path)

    ofertas = [
         {
            "enlace": "https://example.com/1",
            "nombre": "Backend Java",
            "descripcion": "Desarrollo de APIs con Java.",
        },
        {
            "enlace": "https://example.com/2",
            "nombre": "Servicios Java",
            "descripcion": "Desarrollo de servicios con Java.",
        },
    ]
    monkeypatch.setattr(
        clasificar_jobicy,"leer_ofertas_jobicy", lambda ruta: ofertas
    )

    llamadas = []
    fallo_simulado = True

    def gemini_simulado(oferta):
        llamadas.append(oferta["titulo"])
        if fallo_simulado and oferta["titulo"] == "Servicios Java":
            raise RuntimeError("Fallo simulado de Gemini")
        return{"clasificacion":"backend_java","motivo": "Respuesta de prueba."}

    monkeypatch.setattr(
        clasificar_jobicy,"clasificar_con_gemini",gemini_simulado
    )

    with pytest.raises(RuntimeError,match="Fallo simulado de Gemini"):
        clasificar_jobicy.main([])

    ruta = salidas / "jobicy_clasificacion.json"
    guardadas = json.loads(ruta.read_text(encoding="utf-8"))
    assert[oferta["nombre"] for oferta in guardadas] == ["Backend Java"]

    llamadas.clear()
    fallo_simulado = False

    clasificar_jobicy.main([])

    assert llamadas == ["Servicios Java"]
    guardadas = json.loads(ruta.read_text(encoding="utf-8"))

    assert {oferta["nombre"] for oferta in guardadas} == {
        "Backend Java",
        "Servicios Java",
    }


def test_reclasifica_solo_la_oferta_que_cambio(tmp_path,monkeypatch):
    (tmp_path / "salidas").mkdir()
    monkeypatch.setattr(clasificar_jobicy,"BASE",tmp_path)

    ofertas = [
        {
            "enlace": "https://example.com/1",
            "nombre": "Backend Java",
            "descripcion": "Desarrollo de APIs con Java.",
        },
        {
            "enlace": "https://example.com/2",
            "nombre": "Full-Stack Engineer",
            "descripcion": "Java es un plus.",
        },
    ]
    monkeypatch.setattr(
        clasificar_jobicy,"leer_ofertas_jobicy",lambda ruta: ofertas
    )

    llamadas = []

    def gemini_simulado(oferta):
        llamadas.append(oferta["titulo"])
        return {"clasificacion": "backend_java", "motivo": "Respuesta de prueba. "}

    monkeypatch.setattr(
        clasificar_jobicy,"clasificar_con_gemini",gemini_simulado
    )

    clasificar_jobicy.main([])
    assert llamadas == ["Backend Java","Full-Stack Engineer"]

    llamadas.clear()
    ofertas[1]["descripcion"] = "Desarrollo de servicios backend con Java."

    clasificar_jobicy.main([])
    assert llamadas == ["Full-Stack Engineer"]

