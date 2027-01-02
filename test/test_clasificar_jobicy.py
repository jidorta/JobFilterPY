import pytest

from script import clasificar_jobicy

@pytest.fixture
def clasificaciones_simuladas(monkeypatch):
    guardadas = {}

    def leer(enlaces):
        return{
            enlace: guardadas[enlace]
            for enlace in enlaces
            if enlace in guardadas
        }
    def guardar(clasificacion):
        guardadas[clasificacion["enlace"]] = clasificacion.copy()
        
    monkeypatch.setattr(
        clasificar_jobicy,"leer_clasificaciones_postgres", leer
    )
    monkeypatch.setattr(
        clasificar_jobicy,"guardar_clasificacion_jobicy", guardar
    )
    return guardadas


def test_reanuda_clasificacion_despues_de_un_fallo(
    monkeypatch, clasificaciones_simuladas
):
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
        return {"clasificacion": "backend_java", "motivo": "Respuesta de prueba."}

    monkeypatch.setattr(
        clasificar_jobicy,"clasificar_con_gemini", gemini_simulado
    )

    with pytest.raises(RuntimeError, match="Fallo simulado de Gemini"):
        clasificar_jobicy.main([])

    assert list(clasificaciones_simuladas) == [ofertas[0]["enlace"]]

    llamadas.clear()
    fallo_simulado = False

    clasificar_jobicy.main([])

    assert llamadas == ["Servicios Java"]
    assert set(clasificaciones_simuladas) == {
        ofertas[0]["enlace"], 
        ofertas[1]["enlace"],
    }


def test_reclasifica_solo_la_oferta_que_cambio(
    monkeypatch, clasificaciones_simuladas
):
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
        clasificar_jobicy,"leer_ofertas_jobicy", lambda ruta: ofertas
    )

    llamadas = []

    def gemini_simulado(oferta):
        llamadas.append(oferta["titulo"])
        return {"clasificacion": "backend_java", "motivo": "Respuesta de prueba."}


    monkeypatch.setattr(
        clasificar_jobicy,"clasificar_con_gemini", gemini_simulado
    )

    clasificar_jobicy.main([])
    assert llamadas == ["Backend Java", "Full-Stack Engineer"]

    llamadas.clear()
    nueva_descripcion = "Desarrollo de servicios backend con Java."
    ofertas[1]["descripcion"] = nueva_descripcion

    clasificar_jobicy.main([])

    assert llamadas == ["Full-Stack Engineer"]
    assert(
         clasificaciones_simuladas[ofertas[1]["enlace"]]["descripcion"]
        == nueva_descripcion 
    )
