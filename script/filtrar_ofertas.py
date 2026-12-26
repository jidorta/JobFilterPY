import csv
import re
import json
import unicodedata
import argparse
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DATOS = BASE / "datos"
SALIDAS = BASE / "salidas"
DOMINIOS = (".org", ".com", ".es")
COLUMNAS = ["fecha", "nombre", "descripcion", "correo"]
with (DATOS / "palabras_clave.json").open(encoding="utf-8") as archivo:
    PALABRAS = json.load(archivo)

def normalizar_texto(texto: str):
    """Elimina espacios sobrantes, tildes y convierte a minúsculas."""
    texto = " ".join((texto or "").split()).lower()  # Elimina espacios sobrantes y convierte a minúsculas
    texto = unicodedata.normalize("NFD", texto)  # Normaliza caracteres especiales
    texto = "".join(
        letra for letra in texto
        if unicodedata.category(letra) != "Mn"  # Elimina tildes            
    )
    
    return texto

def detectar_modalidad(descripcion):
    """Identifica la modalidad a partir de frases explícitas."""
    texto = normalizar_texto(descripcion)

    if "hibrido" in texto:
        return "hibrido"

    if "100 % remoto" in texto or "100% remoto" in texto:
        return "remoto"

    return "sin_confirmar" 

def normalizar_correo(correo: str):
   # Elimina espacios y convierte a minúsculas
    return (correo or "").strip().lower() 

def clasificar_ubicacion_espana(ubicacion: str | None)-> str:
    regiones = {
        normalizar_texto(parte)
        for parte in (ubicacion or "").split(",")

    }

    if regiones & {"espana","spain","worldwide"}:
        return "compatible"

    if regiones <= {"romania", "rumania", "usa", "united states", "canada"}:
        return "no_compatible"

    return "por_confirmar"




def correo_valido(correo):
    """Comprueba que el correo tenga un formato válido según las reglas especificadas. """

    correo = normalizar_correo(correo)

    if correo.count("@") != 1:
        return False

    if correo.startswith("@"):
        return False

    if not correo.endswith(DOMINIOS):
        return False

    if any(caracter.isspace() for caracter in correo):
        return False

    usuario, dominio = correo.split("@")

    if dominio.startswith(".") or dominio.endswith("."):
        return False

    if ".." in correo:
        return False

    return True

def normalizar_fecha(texto):
    """Convierte una fecha al formato AAAA-MM-DD"""
    texto = (texto or "").strip()

    if "/" in texto:
        formato = "%d/%m/%Y"
    else:
        formato = "%Y-%m-%d"

    fecha = datetime.strptime(texto, formato)

    return fecha.date().isoformat()

def leer_csv(ruta):
    """Devuelve las filas de un CSV como lista de diccionarios"""
    with open(ruta,newline="", encoding="utf-8") as archivo:
        return list( csv.DictReader(archivo))

filas = leer_csv(DATOS / "ofertas.csv")

def buscar_palabras(nombre, descripcion):
    """Devuelve las palabras clave encontradas sin duplicados"""
    texto = normalizar_texto(nombre + " " + descripcion)

    encontradas = []

    for palabra in re.findall(r"\w+", texto):
        if palabra in PALABRAS:
            clave = PALABRAS[palabra]

            if clave not in encontradas:
                encontradas.append(clave)

    return encontradas

def limpiar(fila):

    """Devuelve la oferta normalizada y los motivos de rechazo"""
    limpia = {
        "fecha": (fila["fecha"] or "").strip(),
        "nombre": normalizar_texto(fila["nombre"]),
        "descripcion": normalizar_texto(fila["descripcion"]),
        "correo": normalizar_correo(fila["correo"])
    }

    motivos = []

    # Validar fecha
    try:    
        limpia["fecha"] = normalizar_fecha(limpia["fecha"]) 
    except ValueError:
        motivos.append("fecha inválida")

    # Validar correo
    if not limpia["correo"]:
        motivos.append("falta el correo")
    elif not correo_valido(limpia["correo"]):
        motivos.append("correo inválido")

    # Buscamos las palabras clave
    palabras = buscar_palabras(limpia["nombre"], limpia["descripcion"])

    limpia["coincidencias"] = ", ".join(palabras)

    #Comprobamos si la oferta nos interesa
    if not palabras:
        motivos.append("sin palabras clave")

    return limpia, motivos

def procesar(filas):
    """Separa las ofertas válidas y rechazasdas y detecta duplicados"""
    validas = []
    rechazadas = []
    vistas = set()

    # 2. Recorremos las ofertas
    for fila in filas:        
        # 3. Limpiamos y validamos cada ofert
        limpia, motivos = limpiar(fila.copy())

        # 4. Creamos una clave para detectar duplicados
        clave = (
            limpia["fecha"],
            limpia["nombre"],
            limpia["descripcion"],
            limpia["correo"]
        )

        # 5. Comprobamos si la oferta está duplicada.
        if not motivos and clave in vistas:
            motivos.append("duplicada")

        # 6. Clasificamos la oferta conservando el texto original
        salida = limpia.copy()
        salida["nombre"] = fila["nombre"]
        salida["descripcion"] = fila["descripcion"]
        salida["modalidad"] = detectar_modalidad(salida["descripcion"])

        if motivos:
            salida["motivo"] = ", ".join(motivos)
            rechazadas.append(salida)
        else:
            validas.append(salida)
            vistas.add(clave)

    # 7. Devolvemos las dos listas            
    return validas, rechazadas

def filtrar_por_modalidad(ofertas,modalidad):
    """Devuelve las ofertas que coinciden con la modalidad solicitada"""
    return [
        oferta for oferta in ofertas
        if oferta["modalidad"] == modalidad
    ]

def buscar_ofertas(ofertas,palabra=None,modalidad=None, desde=None, hasta=None):
    """Devuelve las ofertas que cumplen los filtros indicados"""
    resultados = ofertas

    fecha_minima = normalizar_fecha(desde) if desde else None
    fecha_maxima = normalizar_fecha(hasta) if hasta else None

    if fecha_minima and fecha_maxima and fecha_minima > fecha_maxima:
        raise ValueError("La fecha de --desde debe ser anterior o igual a --hasta.")

    if modalidad:
        resultados = filtrar_por_modalidad(resultados, modalidad)

    if palabra:
        palabra_normalizada = normalizar_texto(palabra)
        palabra_clave = PALABRAS.get(palabra_normalizada,palabra_normalizada)

        resultados = [
            oferta for oferta in resultados
            if palabra_clave in oferta["coincidencias"].split(", ")
        ]

    if fecha_minima:
        resultados = [
            oferta for oferta in resultados
            if oferta["fecha"] >= fecha_minima
        ]
    
    if fecha_maxima:
        resultados = [
            oferta for oferta in resultados
            if oferta["fecha"] <= fecha_maxima
        ]
        
    return resultados

def escribir_csv(ruta, filas, columnas):
    """Escribe un CSV con las filas y columnas especificadas"""
    with open(ruta, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=columnas)
        escritor.writeheader()
        escritor.writerows(filas)

def main():
    """Ejecuta el proceso de filtrado de ofertas"""
    parser = argparse.ArgumentParser(description="Filtra ofertas de empleo.")
    parser.add_argument(
        "--modalidad",
        choices=["remoto","hibrido", "sin_confirmar"],
        help="Muestra las ofertas válidas de esta modalidad.",
    )
    parser.add_argument(
        "--palabra",
        help="Filtra por una palabra clave, como java o python.",
    )
    parser.add_argument(
         "--desde",
        help="Muestra ofertas desde esta fecha, inclusive (AAAA-MM-DD).",
    )
    parser.add_argument(
        "--hasta",
        help="Muestra ofertas hasta esta fecha, inclusive (AAAA-MM-DD).",
    )
    argumentos = parser.parse_args()

    # 1. Leemos las ofertas
    filas = leer_csv(DATOS / "ofertas.csv")

    # 2. Procesamos las ofertas
    validas, rechazadas = procesar(filas)

    # Creamos la carpeta de salidas
    SALIDAS.mkdir(exist_ok=True)

    #Definimos las columnas de salida
    columnas = [
        "fecha",
        "nombre",
        "descripcion",
        "correo",
        "coincidencias",
        "modalidad",
    ]
    # 3. Guardamos los resultados
      # Guardamos las ofertas válidas
    escribir_csv(
        SALIDAS / "ofertas-validas.csv",
        validas,
        columnas
    )

    # Guardamos las ofertas rechazadas
    escribir_csv(
        SALIDAS / "ofertas-rechazadas.csv",
        rechazadas,
        columnas + ["motivo"]
    )

    if argumentos.modalidad or argumentos.palabra or argumentos.desde:
       try:
         resultados = buscar_ofertas(
           validas,
           palabra = argumentos.palabra,
           modalidad = argumentos.modalidad, 
           desde=argumentos.desde,
           hasta=argumentos.hasta,
       )
       except ValueError as error:
           parser.error(str(error))

           
    ruta_filtradas = SALIDAS / "ofertas-filtradas.csv"
    escribir_csv(ruta_filtradas,resultados,columnas)

    print (f"Ofertas encontradas: {len(resultados)}")
    for oferta in resultados:
        print(oferta["nombre"])

if __name__ == "__main__":
    main()
