import csv
import re
import unicodedata
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DATOS = BASE / "datos"
SALIDAS = BASE / "salidas"

DOMINIOS = (".org", ".com", ".es")


COLUMNAS = ["fecha", "nombre", "descripcion", "correo"]

PALABRAS ={
    "programador": "programador",
    "java" : "java",
    "python" : "python",
    "sistemas" : "sistemas",
    "microinformatico" : "microinformatico"
}

def normalizar_texto(texto: str):
    """Elimina espacios sobrantes, tildes y convierte a minúsculas."""
    texto = " ".join((texto or "").split()).lower()  # Elimina espacios sobrantes y convierte a minúsculas
    texto = unicodedata.normalize("NFD", texto)  # Normaliza caracteres especiales
    texto = "".join(
        letra for letra in texto
        if unicodedata.category(letra) != "Mn"  # Elimina tildes            
    )
    
    return texto

assert normalizar_texto("  PROGRAMADOR   JAVA ") == "programador java"
assert normalizar_texto("Microinformático") == "microinformatico"
assert normalizar_texto("TÉCNICO DE SISTEMAS") == "tecnico de sistemas"
assert normalizar_texto("") == ""
assert normalizar_texto(None) == ""

print ("Pruebas de normalizar_texto superadas")

def normalizar_correo(correo: str):
   # Elimina espacios y convierte a minúsculas
    return (correo or "").strip().lower() 

assert normalizar_correo("  RRHH@EMPRESA.COM ") == "rrhh@empresa.com"
assert normalizar_correo("Empleo@Empresa.ES") == "empleo@empresa.es"
assert normalizar_correo("") == ""
assert normalizar_correo(None) == ""
print ("Pruebas de normalizar_correo superadas")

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

print("Pruebas de correo_valido superadas")

def normalizar_fecha(texto):
    """Convierte una fecha al formato AAAA-MM-DD"""
    texto = (texto or "").strip()

    if "/" in texto:
        formato = "%d/%m/%Y"
    else:
        formato = "%Y-%m-%d"

    fecha = datetime.strptime(texto, formato)

    return fecha.date().isoformat()

assert normalizar_fecha("13/12/2026") == "2026-12-13"
assert normalizar_fecha("2026-12-13") == "2026-12-13"
assert normalizar_fecha("  05/01/2026 ") == "2026-01-05"

print("Pruebas de normalizar_fecha superadas")

def leer_csv(ruta):
    """Devuelve las filas de un CSV como lista de diccionarios"""
    with open(ruta,newline="", encoding="utf-8") as archivo:
        return list( csv.DictReader(archivo))

filas = leer_csv(DATOS / "ofertas.csv")

for fila in filas:
    print(fila["nombre"])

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

assert buscar_palabras(
    "Backend remoto", "Experiencia en Python"
) == ["python"]

assert buscar_palabras(
    "Técnico Microinformático", "Soporte técnico"
) == ["microinformatico"]

assert buscar_palabras(
    "Administrador de Sistemas", "Linux"
) == ["sistemas"]

assert buscar_palabras(
    "Administrativo", "Gestión de facturas"
) == []

assert buscar_palabras(
    "Frontend", "JavaScript"
) == []

print("Pruebas de buscar_palabras superadas")

filas = leer_csv(DATOS / "ofertas.csv")

for fila in filas:
    palabras = buscar_palabras(fila["nombre"], fila["descripcion"])

    print(f"{fila['nombre']}: {', '.join(palabras)}")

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

    # 1. Inicializamos las listas y el conjunto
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

        if motivos:
            salida["motivo"] = ", ".join(motivos)
            rechazadas.append(salida)
        else:
            validas.append(salida)
            vistas.add(clave)

    # 7. Devolvemos las dos listas            
    return validas, rechazadas

filas = leer_csv(DATOS / "ofertas.csv")
validas, rechazadas = procesar(filas)

print(f"Total de ofertas: {len(filas)}")
print(f"Ofertas válidas: {len(validas)}")
print(f"Ofertas rechazadas: {len(rechazadas)}")

print("\nOFERTAS VÁLIDAS")

for oferta in validas:
    print(f"{oferta['nombre']} - {oferta['coincidencias']}")

assert len(validas) + len(rechazadas) == len(filas)

assert all("motivos" not in oferta for oferta in validas)

assert all("motivo" in oferta for oferta in rechazadas)

print("Pruebas de procesar superadas")

oferta = {
    "fecha": "2026-12-13",
    "nombre": "Programador Java",
    "descripcion": "Spring Boot",
    "correo": "rrhh@empresa.com"
}

validas_test,rechazadas_test = procesar([oferta, oferta])

assert len(validas_test) == 1
assert len(rechazadas_test) == 1
assert rechazadas_test[0]["motivo"] == "duplicada"

print("Prueba de duplicados superada")

def escribir_csv(ruta, filas, columnas):
    """Escribe un CSV con las filas y columnas especificadas"""
    with open(ruta, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=columnas)
        escritor.writeheader()
        escritor.writerows(filas)

def main():
    """Ejecuta el proceso de filtrado de ofertas"""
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
        "coincidencias"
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

    # 4. Mostramos un resumen
    print(f"Ofertas leídas: {len(filas)}")
    print(f"Ofertas válidas: {len(validas)}")
    print(f"Ofertas rechazadas: {len(rechazadas)}") 

if __name__ == "__main__":
    main()
