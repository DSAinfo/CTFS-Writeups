import base64
import xml.etree.ElementTree as ET
import pyzipper
from Crypto.Cipher import AES

# ESTE SCRIPT DEBE EJECUTARSE DESDE LA CARPETA DEL RETO 

KEY = bytes.fromhex(
    "4e9906e8fcb66cc9faf49310620ffee8f496e806cc057990209b09a433b66c1b"
)

XML_PATH = (
    "./SYSVOL/shellmates.local/Policies/"
    "{B8F73A60-47EF-4DB4-B9F8-D37F3C542E81}/"
    "Machine/Preferences/Groups/Groups.xml"
)

ZIP_PATH = "./handover.zip"

def decrypt_gpp(cpassword: str) -> str:

    #Repara el padding de Base64
    padded = cpassword + "=" * (-len(cpassword) % 4)
    ct = base64.b64decode(padded)

    #Descifra con AES-256_CBC
    cipher = AES.new(KEY, AES.MODE_CBC, IV=b"\x00" * 16)

    #Elimina el padding PKCS#7
    pt = cipher.decrypt(ct)
    pad = pt[-1]

    #Decodifica a texto legible
    return pt[:-pad].decode("utf-16-le")

def extract_cpasswords(xml_path: str) -> list[str]:
    tree = ET.parse(xml_path)
    root = tree.getroot()

    #Busca cualquier etiqueta que tenga el atributo cpassword
    return [
        elem.attrib["cpassword"]
        for elem in root.iter()
        if "cpassword" in elem.attrib
    ]

for cpassword in extract_cpasswords(XML_PATH):
    print(f"cpassword: {cpassword}")
    cpw_descifrado = decrypt_gpp(cpassword)
    print(f"cpassword descifrado: {cpw_descifrado}\n")

    with pyzipper.AESZipFile(ZIP_PATH, "r") as zf:
        zf.setpassword(cpw_descifrado.encode("utf-8"))
        zf.extractall()
        flag = zf.read("flag.txt").decode("utf-8")
        print(f"{flag.strip()}")