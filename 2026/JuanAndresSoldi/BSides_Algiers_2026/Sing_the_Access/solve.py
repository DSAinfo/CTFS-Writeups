import requests
import urllib3
import time
import io
import zipfile
import re

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

URL = input("Ingresar la URL de la instancia: ").rstrip("/") + "/"

credenciales = {"email": "yacine.b@shellmates.club","password": "ghostwriter"}

session = requests.Session()
session.verify = False

login = session.post(URL+"session", timeout=5, data=credenciales, allow_redirects=False)

print("Login status:", login.status_code)

if login.status_code == 302:
    print("Sesión iniciada")

# SE SUBE LA PRESENTACION
with open("presentacion.odp", "rb") as archivo:
    respuesta = session.post(
        URL + "api/documents",
        timeout=5,
        files={
            "file": (
                "presentacion.odp",
                archivo,
                "application/vnd.oasis.opendocument.presentation"
            )
        }
    )

if respuesta.status_code == 201:
    print("Presentación subida")

document_id = respuesta.json()["id"]
print("Document ID:", document_id)

# SE CONVIERTE LA PRESENTACION DE ODP A PPTS
conversion = session.post(URL + "api/conversions", timeout=5, json={"document_id": document_id,"target_format": "pptx"})

if conversion.status_code == 202:
    print("Conversión exitosa")

job_id = conversion.json()["id"]
print("Job ID:", job_id)

# SE ESPERA A QUE TERMINE LA CONVERSION
artifact_id = None
limite = time.time() + 120

while time.time() < limite:

    estado = session.get(URL + "api/conversions/" + job_id,timeout=5)
    job = estado.json()
    artifacts = job.get("artifacts", [])

    if artifacts:
        artifact_id = artifacts[0]["id"]
        break

    time.sleep(2)

if artifact_id is None:
    print("Tiempo de espera agotado o no se generó ningún artefacto")
    exit()

print("Artifact ID:", artifact_id)

# SE LEE conversion.log DEL ARCHIVO CONVERTIDO

convertido = session.get(URL + "api/artifacts/" + artifact_id + "/content",timeout=30)

if convertido.status_code != 200:
    print("Error descargando el artefacto",)
    exit()

print("Archivo convertido obtenido")
pptx = zipfile.ZipFile(io.BytesIO(convertido.content))
ruta = "ppt/media/conversion.log"

if ruta in pptx.namelist():
    log = pptx.read(ruta)
    contenido = log.decode("utf-8", errors="replace")
    patron = rf"job=(job_[a-z0-9]+) claimed requester={re.escape('s.meziane@shellmates.club')}"
    coincidencias = re.findall(patron, contenido)

    if len(coincidencias) == 0:
        print("No se encontró el job del documento de Sarah")
        exit()

    job_id = coincidencias[0]
    print("Job ID del documento de Sarah:", job_id)

    resultado = session.get(URL + "api/conversions/" + job_id + "/result",timeout=30)

    if resultado.status_code == 200:
        with open("archivo_objetivo.pptx", "wb") as archivo:
            archivo.write(resultado.content)

        archivo_sarah = zipfile.ZipFile(io.BytesIO(resultado.content))
        print("Archivo descargado correctamente")
    else:
        print("Error al descargar archivo")
else:
    print("No se encontró:", ruta)