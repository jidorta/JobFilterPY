from script import clasificar_jobicy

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

