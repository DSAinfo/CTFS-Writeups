# ORDER ORDER

## Descripción

> *"Can you try to get the flag from our website. I've prepared my queries everywhere! I think!"*

* **Categoría:** Web

* **Autor:** `Darkraicg492`

* **Enlace:** <https://learn.cylabacademy.org/library/752?page=1&difficulty=3&category=1&event=79>

---

## Resolución

Una vez instanciado el reto, se puede ingresar a la aplicación web donde se muestra la página de **Home**

![image1](img/image1.png)

Se puede ver que en la parte derecha hay opciones para registrarse e ingresar con una cuenta, por lo que se procede con una cuenta de prueba.

![image2](img/image2.png)

Una vez iniciada la sesión se puede ver que aparecen otras ventanas de **Dashboard**, **Expenses** e **Inbox**

![image3](img/image3.png)

Revisando cada una:

![image4](img/image4.png)
![image5](img/image5.png)
![image6](img/image6.png)

La descripción del reto menciona que hay **“queries”** (consultas) por todas partes, por lo que al ser un reto de categoría **Web** ya podemos inferir que probablemente la explotación de la vulnerabilidad se trate de inyecciones **SQL**.

Podemos probar entonces intentando realizar una inyección en el apartado de **Expenses**, que es el único que permite ingresar datos.

![image7](img/image7.png)

Inyectando un payload `prueba’` para intentar que salte un error y clickeando en **Add Expense**, nada sucede. Simplemente se añade la expensa a la lista

![image8](img/image8.png)

Tampoco sucede nada al generar un reporte con **Generate Report**, simplemente se muestra un cartel indicando que el reporte se generó exitosamente y que se puede ver en el apartado **Inbox**. Allí vemos que efectivamente se creó, pero tampoco hay señales de que haya logrado realizar una inyección.

![image9](img/image9.png)

Al descargarlo, vemos que el reporte contiene únicamente los datos que especificamos al añadir la expensa

![image10](img/image10.png)

Teniendo en cuenta que estas pruebas no tuvieron éxito, la otra posibilidad es que la inyección sea posible en el ingreso de credenciales de la cuenta. El campo de **Email** no permite colocar espacios y requiere el ingreso del caracter `’@’`, por lo que el primer intento de inyección se realiza en el campo de **Username**, dejando los otros dos igual que en el primer intento.

![image11](img/image11.png)

Al ingresar nuevamente a **“Home”** todo sigue como antes, pero si volvemos a realizar el mismo proceso de añadir una expensa, generar un reporte con la misma y revisar el apartado de **“Inbox”** al ingresar vemos que:

![image12](img/image12.png)

Efectivamente ahora sí pudimos generar el error, y se puede confirmar que la inyección es posible dentro del nombre de usuario de la cuenta. Esto también explica en cierta forma el nombre del reto (**ORDER ORDER**, se repite dos veces la palabra orden), ya que en las inyecciones de segundo orden la vulnerabilidad no se explota la primera vez que se ingresa el payload malicioso, sino que sale a la luz cuando otro código vuelve a leer este payload y lo concatena con otra consulta. En este caso se puede ver que, si bien el campo vulnerable es el nombre de usuario de la cuenta, la inyección se hace efectiva al generar el reporte.

Al intentar descargar este nuevo reporte, también obtenemos un error.

![image13](img/image13.png)

Teniendo en cuenta la información obtenida, se procedieron a realizar consultas inyectando distintos payloads para intentar averiguar las tablas y columnas que conforman la base de datos. A través de varias consultas se pudo determinar que el motor de la base de datos es **SQLite**, ya que se obtenían errores utilizando otras sintaxis para los nombres de las tablas. Teniendo en cuenta que la inyección está relacionada con la generación del reporte, se pudo inferir también que probablemente si realizamos un típico `UNION SELECT` para este caso, es posible que necesitemos tres columnas, debido a que los archivos descargados de los reportes tienen esa misma cantidad.

Entonces, luego de inyectar un gran número de payloads se tuvo éxito con el siguiente:

```sql
' UNION SELECT name,NULL,NULL FROM sqlite_master WHERE type='table'--
```

Tal como se mencionó, es un `UNION SELECT` con tres columnas con la sintaxis de **SQLite**, intentando leer de `sqlite_master` que es donde se guarda el esquema completo de la base de datos. Revisando el **Inbox**, no se generó error.

![image14](img/image14.png)

Y al revisar el archivo descargado, vemos que se listaron las tablas de la base de datos.

![image15](img/image15.png)

Llama la atención claramente la tabla **`“aDNyM19uMF9mMTRn”`**, que luego de analizar su nombre se pudo comprobar que es un texto codificado en **Base64**.

![image16](img/image16.png)

El texo decodificado **`“h3r3_n0_f14g”`** indica que probablemente en esta tabla se encuentre la flag.

Se sabe entonces en cual es la tabla en la que seguramente resida la flag. Intentando ahora obtener su contenido con:

```sql
' UNION SELECT * FROM aDNyM19uMF9mMTRn–
```

Se obtiene este error:

![image17](img/image17.png)

Añadiendo una columna:

```sql
' UNION SELECT *,NULL FROM aDNyM19uMF9mMTRn–
```

La conversión ya no genera error y en el reporte descargado se puede ver que efectivamente en esta tabla se encuentra la flag:

![image18](img/image18.png)

```text
academy{s3c0nd_0rd3r_1t_1s_b7405f26}
```

La vulnerabilidad explotada en este reto se basa en la inyección de código en una consulta SQL (`CWE-89`: Improper Neutralization of Special Elements used in an SQL Command), por lo que entra claramente dentro de la clasificación **OWASP Top 10 2025, A04: Injection** 

---

## Script

Para utilizarlo requiere instanciar el reto e ingresar por consola la URL de la instancia. Para que funcione correctamente es importante que no se hayan generado reportes previamente con dicha instancia.

[`solve.py`](./solve.py)