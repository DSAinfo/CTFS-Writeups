# HASHGATE

## Descripción

> *"You have gotten access to an organisation's portal. Submit your email and password, and it redirects you to your profile. But be careful: just because access to the admin isn’t directly exposed doesn’t mean it’s secure. Maybe someone forgot that obscurity isn’t security... Can you find your way into the admin’s profile for this organisation and capture the flag?"*

* **Categoría:** Web

* **Autor:** `Yahaya Meddy`

* **Enlace:** <https://learn.cylabacademy.org/library/750?page=1&difficulty=2&event=79&category=1>

---

## Resolución

En este desafío no se nos brinda un enlace a una página web, sin contar con ningún archivo adicional. Al ingresar al link, se muestra una pantalla de inicio de sesión

![image1](img/image1.png)

Realizar diferentes intentos de inicio de sesión es inutil, aunque se cumpla con el formato que pide la página. Siempre devuelve un mensaje de credenciales inválidas

![image2](img/image2.png)

![image3](img/image3.png)

Sin embargo, al analizar el source de la página con **DevTools**, se puede ver que se encuentran en ella las credenciales que permiten ingresar.

![image4](img/image4.png)

Al introducir el email `guest@cylabacademy.org` y la contraseña `guest` en el login, la página muestra este mensaje

![image5](img/image5.png)

La URL que se muestra al ingresar a dicha página es:

`http://xebec.cylabacademy.net:42563/profile/user/e93028bdc1aacdfb3687181f2031765d`

Estaríamos entonces dentro de la página de nuestro perfil de **“Guest”**. De esto se puede ver que nuestra cuenta tiene un identificador asignado (`ID: 3000`). Observando la URL vemos que nos encontramos dentro de `profile/user`, es decir nuestro perfil de usuario, tal como se mencionó anteriormente. Sin embargo, de la URL podemos notar que también que hay un código de 32 caracteres hexadecimales asociado a nuestro perfil (`e93028bdc1aacdfb3687181f2031765d`), lo cual se asemeja a un hash **MD5**. Como este código está asociado a nuestro perfil, podría estar relacionado con el ID que tenemos asignado.

Utilizando algún decodificador obtenemos que:

![image6](img/image6.png)

Efectivamente, el código presente en la URL es el hash en **MD5** del número `3000`. La aplicación usa MD5 para generar los identificadores para brindar acceso a las páginas de los perfiles de los usuarios.

A partir de esto, se puede entonces generar hashes con distintos números de ID para intentar acceder a los perfiles de otros usuarios. Para probar con muchos usuarios e intentar dar con el `admin` por fuerza bruta, se empezó generando hases correspondientes a los IDs de `0` a `100`, y simplemente concatenando el MD5 obtenido a la url `http://xebec.cylabacademy.net:42563/profile/user/` e imprimiendo la respuesta que da el servidor para cada caso. Este proceso se automatizó para no probar todos los hashes manualmente.

```python
for id in range(0, 100):
    hash = hashlib.md5(str(id).encode()).hexdigest()
    respuesta = requests.get(f"{URL}/profile/user/{hash}")
    print(f"ID {id}: {respuesta.text}")
```

 Con este script se presentó el problema de que siempre se obtenía la respuesta de que no se encontró al usuario ("User not found"). Se supuso entonces que quizás el ID del `guest` es el primero, por lo que simplemente se modificó el rango de IDs a checkear (`3000` a `3100`)
 
 ```python
for id in range(3000, 3100):
```

Con el script modificado, observando la salida de los primeros resultados en la terminal:

![image7](img/image7.png)

Vemos que la mayoría de los IDs no corresponden a un usuario existente, pero en el `3017` la respuesta obtenida es la de la cuenta del administrador, que nos brinda automáticamente la flag:

```text
academy{id0r_unl0ck_e2925720}
```

La vulnerabilidad de este reto entonces radica en que el servidor usa un identificador predecible (hash en MD5) para dar acceso a los perfiles de usuarios, lo cual es un ejemplo de referencia directa insegura a objetos (**IDOR**) correspondiente a **OWASP Top 10 2025, A01: Broken Access Control**. Al ingresar a un perfil, no se verifica que el usuario que ingresa sea efectivamente el dueño del perfil o esté autorizado para verlo.

---

## Script

Para utilizarlo requiere instanciar el reto e ingresar por consola la URL de la instancia.

[`solve.py`](./solve.py)