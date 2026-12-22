# POLICIES

## Descripción

> *"Policies ... , hmm"*

* **Categoría:** Forensics

* **Autor:** `Ayan0k0ji`

* **Archivos adjuntos:** [`Policies.zip`](./adjuntos/Policies.zip)

* **Enlace:** <https://bsides.shellmates.club/challenges#Policies-110>

---

## Resolución

El desafío brinda únicamente un archivo llamado `Policies.rar`. Al descomprimirlo se ven tres cosas: un `README.txt`, otro archivo comprimido llamado `handover.zip`, y una carpeta `SYSVOL`

![image1](img/image1.png)

El contenido del README dice:

> **“POLICIES**
>
> An old workstation deployment bundle turned up during the archive migration.  
> The handover note says the archive password matched the archive service account  
> when this policy snapshot was taken. Recover the handover.”

Con esto sabemos que claramente el archivo de interés es el `handover`, que al abrirlo nos muestra que efectivamente la flag se encuentra allí dentro.

![image2](img/image2.png)

Sin embargo, si intentamos simplemente descomprimir el archivo para leer el contenido de la flag nos vamos a encontrar con que para ello necesitamos una contraseña. El objetivo de este reto es, entonces, encontrar la contraseña de este archivo para poder obtener la flag.

Lo único que resta ver, entonces, es la carpeta `SYSVOL`. Dentro de ella hay un archivo llamado `Groups.xml`, en la ruta:

`SYSVOL/shellmates.local/Policies/{B8F73A60-47EF-4DB4-B9F8-D37F3C542E81}/Machine/Preferences/Groups/Groups.xml`

Llama la atención esta ruta tan específica para contener dicho archivo. Teniendo en cuenta esto y la nota del `README.txt`, buscando en la web se pudo reconocer que esta estructura corresponde a un snapshot de **Active Directory**, el servicio de directorio de Microsoft que se usa para administrar de forma centralizada redes de computadoras Windows.

Esto es, entonces, una pista que hace que todo apunte a la vulnerabilidad de **Active Directory / Group Policy Preferences (GPP) (`MS14-025`)**.

Históricamente, las **Group Policy Preferences (GPP)** de Windows permitían almacenar contraseñas de cuentas locales o de servicio en `SYSVOL` bajo el atributo `cpassword` dentro del archivo `Groups.xml`. Aunque el valor se cifra con `AES-256-CBC`, la clave utilizada para ello fue publicada por Microsoft en su documentación, permitiendo a cualquier usuario con lectura sobre `SYSVOL` revertir el cifrado y recuperar la contraseña. La nota del `README.txt` indica que la contraseña del archivo `handover.zip` coincide con la contraseña cifrada en el campo `cpassword`.

Para cifrar o descifrar en `AES-256-CBC`, se necesita una clave y un IV. La especificación de Microsoft **“MS-GPPREF, Group Policy Preferences”** define el formato de la criptografía de `cpassword`:

- Clave estática de 32 bytes.
- IV de 16 bytes, todo en `0`
- `cpassword` codificado en Base64
- Codificación final en `UTF-16LE`

Tal como se explicó dicha clave es igual para todo dominio Active Directory y fue publicada por Microsoft, por lo que se puede encontrar en su documentación

![image3](img/image3.png)

Analizando el archivo `Groups.xml`, vemos que allí está presente el valor encriptado de `cpassword`

```xml
cpassword="p0W3Om4YaoyoZ6NlfNGsVZAxeYn2fu+XpZ9Y1TwA5PP4+WeWULt7Qg6GZqt7HLLRM/4TBjgPoM1y86jqB4pG5RlVDJveCw1+laMNXE3xaEk"
```

Con esto ya contamos entonces con todos los elementos para descifrar dicha contraseña de acuerdo a la especificación

![image4](img/image4.png)

Como resultado obtenemos la salida:

```text
6VocjlW5DAldrgK8h6JyuD-jw_tlsOvK
```

La ingresamos como contraseña para descomprimir `handover.zip`y vemos que efectivamente el mismo se descomprime y dentro de su TXT se encuentrafla flag del reto:

```text
shellmates{QU1CK_D0P4M1N3_B3F0R3_R34L1TY_H1T}
```

Este reto explota la vulnerabilidad **Active Directory / Group Policy Preferences (GPP) – Exposición de credenciales cifradas con clave estática (`MS14-025`)**. El mismo entra dentro de la clasificación **OWASP Top 10:2025 – A04: Cryptographic Failures** (uso de una clave simétrica fija y públicamente conocida para proteger secretos).

---

## Script

Es importante ejecutarlo desde la carpeta desde la carpeta del reto (obtenida al descomprimir `Policies.rar`) para que funcione correctamente.

[`solve.py`](./solve.py)