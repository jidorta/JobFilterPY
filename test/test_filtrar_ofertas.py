from script.filtrar_ofertas import (buscar_ofertas, clasificar_ubicacion_espana,
    detectar_modalidad, filtrar_por_modalidad)

import pytest
 
from script.filtrar_ofertas import(
    DATOS,
    buscar_palabras,
    correo_valido,
    leer_csv,
    normalizar_correo,
    normalizar_fecha,
    normalizar_texto,
    procesar,
    detectar_modalidad,
    clasificar_ubicacion_espana,
)

def test_normalizar_texto():
    assert normalizar_texto("  PROGRAMADOR   JAVA ") == "programador java"
    assert normalizar_texto("Microinformático") == "microinformatico"
    assert normalizar_texto("TÉCNICO DE SISTEMAS") == "tecnico de sistemas"
    assert normalizar_texto("") == ""
    assert normalizar_texto(None) == ""

def test_normalizar_correo():
    assert normalizar_correo("  RRHH@EMPRESA.COM ") == "rrhh@empresa.com"
    assert normalizar_correo("Empleo@Empresa.ES") == "empleo@empresa.es"
    assert normalizar_correo("") == ""
    assert normalizar_correo(None) == ""

def test_correo_valido():
    assert correo_valido("empleo@empresa.com")
    assert correo_valido("rrhh@empresa.es")
    assert correo_valido("trabajo@empresa.org")

    assert not correo_valido("@empresa.com")
    assert not correo_valido("empleoempresa.com")
    assert not correo_valido("empleo@@empresa.com")
    assert not correo_valido("empleo@empresa")
    assert not correo_valido("empleo@.com")
    assert not correo_valido("empleo@empresa.net")
    assert not correo_valido("empleo empresa@gmail.com")
    assert not correo_valido("")

def test_normalizar_fecha():
    assert normalizar_fecha("13/12/2026") == "2026-12-13"
    assert normalizar_fecha("2026-12-13") == "2026-12-13"
    assert normalizar_fecha("  05/01/2026 ") == "2026-01-05"

def test_buscar_palabras():
    assert buscar_palabras("Backend remoto", "Experiencia en Python") == ["python"]
    assert buscar_palabras("Técnico Microinformático", "Soporte técnico") == ["microinformatico"]
    assert buscar_palabras("Administrador de Sistemas", "Linux") == ["sistemas"]
    assert buscar_palabras("Administrativo", "Gestión de facturas") == []
    assert buscar_palabras("Frontend", "JavaScript") == []

def test_buscar_palabras_agrupa_variantes_sin_duplicarlas():
    assert buscar_palabras("Programadora", "Buscamos desarrollador") == ["programador"]

def test_buscar_ofertas_combina_palabra_y_modalidad():
    java_remoto =  {"coincidencias": "programador, java", "modalidad": "remoto"}
    java_hibrido =  {"coincidencias": "java", "modalidad": "hibrido"}
    python_remoto =  {"coincidencias": "python", "modalidad": "remoto"}

    ofertas = [java_remoto,java_hibrido,python_remoto]

    resultado = buscar_ofertas(ofertas,palabra="JAVA", modalidad="remoto")

    assert resultado == [java_remoto]

def test_buscar_ofertas_desde_incluye_la_fecha_indicada():
    anterior = {"nombre": "Oferta anterior", "fecha": "2026-12-12"}
    del_mismo_dia = {"nombre": "Oferta del mismo día", "fecha": "2026-12-13"}
    posterior ={"nombre": "Oferta posterior", "fecha": "2026-12-14"}

    ofertas = [anterior,del_mismo_dia,posterior]

    resultado = buscar_ofertas(ofertas,desde="2026-12-13")

    assert resultado == [del_mismo_dia,posterior]

def test_buscar_ofertas_entre_fechas_incluye_los_limites():
    anterior = {"fecha": "2026-12-12"}
    del_mismo_dia = {"fecha": "2026-12-13" }
    posterior= {"fecha": "2026-12-14"}

    resultado = buscar_ofertas(
          [anterior, del_mismo_dia, posterior],
        desde="2026-12-13",
        hasta="2026-12-13",
    )

    assert resultado == [del_mismo_dia]

def test_buscar_ofertas_rechaza_un_intervalo_invertido():
    with pytest.raises(ValueError,match="anterior o igual"):
        buscar_ofertas([],  desde="2026-12-14", hasta="2026-12-12")

def test_procesar_clasifica_todas_las_ofertas():
    filas = leer_csv(DATOS / "ofertas.csv")
    validas, rechazadas = procesar(filas)

    assert len(validas) + len(rechazadas) == len(filas)
    assert all("motivo" not in oferta for oferta in validas)
    assert all("motivo" in oferta for oferta in rechazadas)

def test_detectar_modalidad():
    assert detectar_modalidad("Trabajo 100 % remoto") == "remoto"
    assert detectar_modalidad("Modelo HÍBRIDO") == "hibrido"
    assert detectar_modalidad("Posibilidad de teletrabajo") == "sin_confirmar"

def test_filtrar_por_modalidad_devuelve_solo_ofertas_remotas():
    oferta_remota = {"nombre": "Programador Java", "modalidad": "remoto"}
    oferta_hibrida = {"nombre": "Backend Python", "modalidad": "hibrido"}
    oferta_sin_confirmar = {
        "nombre": "Técnico microinformático",
        "modalidad": "sin_confirmar",
    }

    ofertas = [oferta_remota, oferta_hibrida, oferta_sin_confirmar]

    resultado = filtrar_por_modalidad(ofertas,"remoto")

    assert resultado == [oferta_remota]

def test_clasificar_ubicacion_espana():
    assert clasificar_ubicacion_espana("España") == "compatible"
    assert clasificar_ubicacion_espana("USA, Worldwide") == "compatible"
    assert clasificar_ubicacion_espana("Romania") == "no_compatible"
    assert clasificar_ubicacion_espana("USA, Europe") == "por_confirmar"
    assert clasificar_ubicacion_espana("EMEA") == "por_confirmar"
    assert clasificar_ubicacion_espana(None) == "por_confirmar"



def test_procesar_rechaza_duplicados_y_conserva_el_texto():
    oferta = {
        "fecha": "2026-12-13",
        "nombre": "Técnico microinformático",
        "descripcion": "Atención a usuarios",
        "correo": "rrhh@empresa.com",
    }

    validas,rechazadas = procesar([oferta,oferta.copy()])

    assert len(validas) == 1
    assert len(rechazadas) == 1
    assert validas[0]["coincidencias"] == "microinformatico"
    assert rechazadas[0]["motivo"] == "duplicada"

    for resultado in (validas[0],rechazadas[0]):
        assert resultado["nombre"] == oferta["nombre"]
        assert resultado["descripcion"] == oferta["descripcion"]