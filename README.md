# JobFilterPY

Buscador de ofertas de empleo desarrollado con **Python, FastAPI y Angular**.
Empezó como un script para filtrar un CSV y ahora permite consultar ofertas
desde la terminal, una API REST y una interfaz web.

## Funcionalidades

- Lee, valida y normaliza las ofertas de un CSV.
- Detecta duplicados y explica por qué se rechaza una oferta.
- Agrupa variantes de palabras clave mediante `datos/palabras_clave.json`.
- Detecta la modalidad de trabajo y permite combinar filtros por palabra
  clave, modalidad y fechas.
- Exporta las ofertas válidas, rechazadas y filtradas a CSV.
- Ofrece orden por fecha y paginación en la API.
- Muestra ofertas de Remotive y Jobicy con su empresa, ubicación admitida
  y enlace al anuncio original.

## Requisitos

- Python 3.14 para la API y las pruebas de Python.
- Node.js 24 LTS y npm para el frontend de Angular.

Los comandos de esta guía están escritos para PowerShell. Si `python` apunta
a otro intérprete en tu equipo, usa el Python con el que instalaste las dependencias.

## PostgreSQL para las clasificaciones de Jobicy

JobFilterPY usa PostgreSQL para guardar y reutilizar las clasificaciones
de Gemini. Las ofertas descargadas se guardan en `salidas/jobicy.json`
y las etiquetas manuales en `salidas/jobicy_evaluacion.json`.

Con Docker Desktop abierto, ejecuta desde la raíz del proyecto:

```powershell
docker compose up -d postgres
Get-Content .\sql\001_clasificaciones_jobicy.sql -Raw |
    docker compose exec -T postgres psql -U jobfilter -d jobfilter -v ON_ERROR_STOP=1
```

La conexión local usa la base de datos `jobfilter`, el usuario `jobfilter`
y el puerto `5433`. Antes de arrancar FastAPI, configura `PGPASSWORD`
en la misma ventana de PowerShell:

```powershell
$clavePostgres = Read-Host "Contraseña de PostgreSQL" -AsSecureString
$env:PGPASSWORD = [System.Net.NetworkCredential]::new("", $clavePostgres).Password
python -m uvicorn script.api:app --reload
```

### Importar clasificaciones de una versión anterior

Si ya tienes `salidas/jobicy_clasificacion.json`, puedes copiar sus
clasificaciones a PostgreSQL desde la raíz del proyecto:

```powershell
python -m script.importar_clasificaciones_postgres
```

El importador pide la contraseña al ejecutarse. Puedes repetir la
importación sin duplicar filas ni sobrescribir las que ya existen.
Si empiezas desde cero, puedes saltarte este paso.

## Ejecutar la aplicación web en local

Abre una terminal en la **raíz del repositorio** e inicia FastAPI:

```powershell
python -m pip install -r requirements.txt
python -m uvicorn script.api:app --reload
```

Abre otra terminal en la **raíz del repositorio** e inicia Angular:

```powershell
cd frontend
npm.cmd ci
npm.cmd start -- --proxy-config src/proxy.conf.json
```

Abre [JobFilterPY](http://localhost:4200). Para probarlo con los datos incluidos,
selecciona **CSV local**, escribe `Java` en **Palabra clave**, elige **Remoto**
y pulsa **Buscar**. Debería aparecer «Programador Java».

## Fuentes de ofertas

### CSV local

Es la fuente predeterminada. Las ofertas de ejemplo están en
`datos/ofertas.csv` y se pueden consultar al arrancar el proyecto.

### Remotive

JobFilterPY lee las ofertas de Remotive desde una **copia JSON local**.

1. Abre la [consulta de ejemplo de Remotive](https://remotive.com/api/remote-jobs?search=java&limit=5).
2. Guarda la respuesta JSON completa como `salidas/remotive.json` desde la
   raíz del repositorio. Crea la carpeta `salidas` si todavía no existe.
3. En Angular, selecciona **Remotive** y pulsa **Buscar**. Deja vacía la palabra
   clave y selecciona **Todas** en modalidad para ver la primera página
   de la copia sin esos filtros.

Para actualizar las ofertas, guarda una respuesta nueva en ese mismo archivo.
También puedes verificar la carga en la [API local](http://127.0.0.1:8000/ofertas?fuente=remotive&limite=2).


### Filtrar ofertas por compatibilidad con España

Al buscar en **Remotive** o **Jobicy**, puedes marcar **Ocultar ofertas
incompatibles con España**. Las ofertas con una ubicación pendiente de
confirmar, como «Europe» o «EMEA», siguen visibles para que puedas revisar
el anuncio original.

Para probarlo desde la API local, añade `excluir_no_compatibles=true`.
Por ejemplo, [consultar Jobicy con el filtro activo](http://127.0.0.1:8000/ofertas?fuente=jobicy&excluir_no_compatibles=true).
### Jobicy

Desde la raíz del repositorio, descarga una muestra de ofertas de Jobicy:

```powershell
python -m script.actualizar_jobicy
```

El comando consulta la API pública de Jobicy y guarda la respuesta en
`salidas/jobicy.json`. Vuelve a ejecutarlo cuando quieras refrescar la copia.

Con la aplicación en marcha, selecciona **Jobicy** y pulsa **Buscar**. También
puedes comprobar la carga en la [API local](http://127.0.0.1:8000/ofertas?fuente=jobicy&limite=2).

La ubicación admitida se muestra tal como la indica la fuente. Consulta el
anuncio original para confirmar si acepta candidaturas desde tu país.

Los archivos de `salidas/` se generan o se guardan en local. Esa carpeta
está incluida en `.gitignore`.

## API REST

La [documentación interactiva](http://127.0.0.1:8000/docs) permite probar
`GET /ofertas` mientras FastAPI está en marcha.

| Parámetro | Uso |
| --- | --- |
| `fuente` | `csv`, `remotive` o `jobicy`. Por defecto, `csv`. |
| `palabra` | Palabra clave, por ejemplo `java`. |
| `modalidad` | `remoto`, `hibrido` o `sin_confirmar`. |
| `desde` y `hasta` | Fechas en formato `AAAA-MM-DD`. Se incluyen ambos días. |
| `orden` | `recientes` o `antiguas`. |
| `limite` | Máximo de ofertas por página. Por defecto, `20`. |
| `desplazamiento` | Número de ofertas que se saltan. Por defecto, `0`. |
| `excluir_no_compatibles` | Con `true`, oculta las ofertas externas clasificadas como incompatibles con España. Por defecto, `false`. |

Prueba una [búsqueda de Java remoto](http://127.0.0.1:8000/ofertas?palabra=JAVA&modalidad=remoto)
o consulta la [segunda página de resultados](http://127.0.0.1:8000/ofertas?limite=2&desplazamiento=2).

`total` cuenta todas las coincidencias y `ofertas` contiene los resultados
de la página solicitada. Una búsqueda sin coincidencias devuelve
`{"total": 0, "ofertas": []}`. Un intervalo de fechas invertido devuelve
`HTTP 400`. Si falta el JSON de la fuente externa seleccionada, la API devuelve
`HTTP 503`.

## Ejecutar el script de terminal

Desde la raíz del repositorio, procesa `datos/ofertas.csv`:

```powershell
python script/filtrar_ofertas.py
```

Para combinar filtros:

```powershell
python script/filtrar_ofertas.py --palabra JAVA --modalidad remoto --desde 2026-12-12 --hasta 2026-12-13
```

El script genera estos archivos en `salidas/`:

- `ofertas-validas.csv` contiene las ofertas válidas.
- `ofertas-rechazadas.csv` contiene las ofertas rechazadas y el motivo.
- `ofertas-filtradas.csv` contiene las coincidencias cuando se aplica algún
  filtro. Cada búsqueda filtrada reemplaza este archivo. Si no hay
  coincidencias, queda solo la cabecera.

El script de terminal utiliza la biblioteca estándar de Python.

## Demo de clasificación de ofertas

La demo compara el filtro por palabras clave con la clasificación por contexto.
Las dos ofertas de ejemplo mencionan Java. Una consiste en desarrollar APIs
con Java y Spring Boot y la otra en crear interfaces con React que consumen
una API escrita en Java.

### Ejecutar sin clave

Desde la raíz del proyecto, en PowerShell:

```powershell
python -m script.demo_clasificacion
```

Muestra qué detecta el filtro por palabras clave y la clasificación esperada
de cada ejemplo.

### Ejecutar con Gemini

Necesitas tu propia clave de la API de Gemini, que puedes crear en
[Google AI Studio](https://aistudio.google.com/apikey).

Desde la raíz del proyecto, en la misma ventana de PowerShell:

```powershell
$clave = Read-Host "Clave de Gemini" -AsSecureString
$env:GEMINI_API_KEY = [System.Net.NetworkCredential]::new("", $clave).Password
python -m script.demo_clasificacion --gemini
```

Pega tu clave cuando PowerShell la pida. La clave queda disponible en esa
sesión. Guárdala fuera del código y del repositorio.

Con `--gemini`, la demo muestra la clasificación y el motivo devueltos por
Gemini para cada ejemplo. Por ahora, esta opción se ejecuta desde la consola
con las dos ofertas de ejemplo.

### Clasificar ofertas reales de Jobicy

El clasificador revisa todas las ofertas de Jobicy que mencionan Java.
Por defecto, hace hasta tres llamadas a Gemini por ejecución. Usa
`--max-nuevas 5` para permitir hasta cinco llamadas o `--max-nuevas 0`
para reutilizar las clasificaciones guardadas y contar las pendientes
sin llamar a Gemini.

| Etiqueta | Significado |
| --- | --- |
| `backend_java` | El desarrollo backend con Java encaja con las tareas y requisitos del puesto. |
| `otro_perfil` | La oferta corresponde a otro perfil, aunque pueda mencionar Java. |
| `dudosa` | La descripción deja dudas sobre el peso de Java en el puesto. |


#### Descargar y clasificar las ofertas

Desde la raíz del proyecto, abre PowerShell y configura `GEMINI_API_KEY`
como se indica en «Ejecutar con Gemini». En esa misma consola, ejecuta:

```powershell
python -m script.actualizar_jobicy
python -m script.clasificar_jobicy
```

El primer comando descarga las ofertas a `salidas/jobicy.json`.
Si ya tienes ese archivo, puedes ejecutar directamente el segundo comando.

El clasificador reutiliza la etiqueta y el motivo guardados cuando el enlace, 
el título y la descripción de la oferta coinciden. 
Solo llama a Gemini para ofertas nuevas o modificadas. El clasificador
guarda el enlace, la etiqueta y el motivo en
`salidas/jobicy_clasificacion.json`. Los archivos de `salidas/` se generan
en local.

#### Consultar la clasificación en la API y en Angular

Arranca FastAPI desde la raíz del proyecto:

```powershell
python -m uvicorn script.api:app --reload
```

Puedes comprobar `clasificacion_ia` y `motivo_ia` en
[la consulta de Jobicy filtrada por Java](http://127.0.0.1:8000/ofertas?fuente=jobicy&palabra=java).
FastAPI asocia la clasificación guardada a cada oferta por su enlace.

En otra consola, desde la raíz del proyecto, arranca Angular:

```powershell
cd frontend
npm.cmd start -- --proxy-config src/proxy.conf.json
```

Si es la primera vez que preparas el frontend, ejecuta `npm.cmd ci` dentro
de `frontend` antes de arrancarlo.

Abre [JobFilterPY](http://localhost:4200/), selecciona **Jobicy** y busca
**java**. Las tarjetas con una clasificación guardada muestran la etiqueta
y su motivo. Las búsquedas usan el JSON local, por lo que navegar por esas
ofertas no requiere volver a llamar a Gemini.

#### Filtrar solo ofertas de Backend Java

En Angular, selecciona **Jobicy**, marca **Solo Backend Java (Jobicy)** y
pulsa **Buscar**. El filtro conserva las ofertas con la etiqueta
`backend_java`. Puedes combinarlo con la palabra clave y los demás
filtros del formulario.

También puedes usarlo directamente en la API:

`GET /ofertas?fuente=jobicy&clasificacion_ia=backend_java`

El filtro usa las etiquetas de Gemini guardadas en PostgreSQL. Si aún
no has clasificado las ofertas de Jobicy, arranca PostgreSQL y ejecuta
`python -m script.clasificar_jobicy` desde la raíz del proyecto. Cada
búsqueda reutiliza las etiquetas guardadas, sin volver a llamar a Gemini.


#### Evaluar las etiquetas de Gemini

Antes de etiquetar, sigue el apartado «Descargar y clasificar las ofertas»
para generar `salidas/jobicy_clasificacion.json`. Desde la raíz del proyecto,
ejecuta estos comandos con el mismo intérprete de Python que usa FastAPI:

```powershell
python -m pip install scikit-learn
python -m script.etiquetar_jobicy
python -m script.evaluar_jobicy
```

El primer script te pide una etiqueta por oferta sin mostrarte la de Gemini.
Si ya tienes `salidas/jobicy_evaluacion.json`, puedes ejecutar directamente
el evaluador. Este muestra la matriz de confusión, los desacuerdos y cuántas
ofertas que marcaste como Backend Java habría dejado fuera el filtro.
La evaluación usa datos guardados y no requiere una clave de Gemini.

Con FastAPI y Angular en marcha, pulsa Ver evaluación de Jobicy para consultar la matriz de confusión, los desacuerdos con Gemini y las ofertas de Backend Java que el filtro dejaría fuera. La pantalla usa las etiquetas que ya guardaste.



## Pruebas

Desde la raíz del repositorio, instala las dependencias de desarrollo y
ejecuta las pruebas de Python:

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

Para ejecutar las pruebas de Angular desde la raíz del repositorio:

```powershell
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend test -- --watch=false
```

## Contexto

Proyecto personal desarrollado con apoyo de inteligencia artificial para
aplicar lo aprendido en mi formación en programación con Python e IA.

## Autor

José Ibán Dorta Piñero