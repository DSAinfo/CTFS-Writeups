# SECRET BOX

## Descripción

> *"This secret box is designed to conceal your secrets. It's perfectly secure—only you can see what's inside. Or can you? Try uncovering the admin's secret."*

* **Categoría:** Web

* **Autor:** `Janice He`

* **Archivos adjuntos:** [`source.tar.gz`](./adjuntos/source.tar.gz)

* **Enlace:** <https://learn.cylabacademy.org/library/747?page=1&difficulty=2&event=79&category=1>

---

## Resolución

Al instanciar el reto, se nos brinda tanto el enlace para ingresar a la web del desafío como el código fuente. Dentro de la página web, lo primero que se muestra es lo siguiente

![image1](img/image1.png)

A partir de esto y de la descripción del reto, vemos que se trata de una página para guardar **“secretos”** de forma segura y que solamente el dueño de los mismos los pueda ver. Sin embargo el propio reto nos dice que intentemos obtener el secreto del admin, por lo que ese es el objetivo de este desafío.

Creando una cuenta de prueba con cualquier credencial e iniciando sesión ingresamos a la página

![image2](img/image2.png)

![image3](img/image3.png)

Allí vemos un apartado de **“My Secrets”** vacío porque aún no creamos ningún secreto. Las únicas opciones que brinda la página son la de cerrar sesión y la de crear un nuevo secreto, que al clickear nos dirije a un apartado para ingresar el contenido de un secreto y subirlo

![image4](img/image4.png)

Ingresando un secreto llamado **“prueba”**, se nos redirige a la página anterior y ahora sí se puede visualizar que efectivamente tenemos un secreto guardado

![image5](img/image5.png)

Una vez analizadas las funcionalidades de la página, podemos concluir que sólamente brinda la opción de ingresar datos en las credenciales de la cuenta o en la creación de secretos. Teniendo en cuenta esto, analizando el código que nos brinda el desafío, podemos encontrar que dentro del archivo `app/src/server.js` están las distintas consultas SQL que realiza el programa para realizar estas acciones. Algunas utilizan consultas parametrizadas, como por ejemplo en la creación de un usuario:

```javascript
const createUserQuery = await db.raw(
	`INSERT INTO users(username, password) VALUES (?, ?)`,
	[username, password]
);
```

Por lo que las consultas de este tipo son seguras y no permiten inyección SQL. Sin embargo, si se analiza el endpoint de la creación de los secretos:

```javascript
app.post('/secrets/create', authMiddleware, async (req, res) => {
	const userId = req.userId;
	if (!userId){
		// if user didn't login, redirect to index page
		res.clearCookie('auth_token');
		return res.redirect('/');
	}

	const content = req.body.content;
	const query = await db.raw(
		`INSERT INTO secrets(owner_id, content) VALUES ('${userId}', '${content}')`
	);

	return res.redirect('/');
});
```

Aquí la entrada del usuario no es sanitizada y es directamente insertada en la consulta SQL

```sql
INSERT INTO secrets(owner_id, content) VALUES ('${userId}', '${content}')
```

Por lo que con esto identificamos la vulnerabilidad, y podemos asegurar que este reto trata de una inyección SQL.

Con esta información, sabíamos que para completar el reto tenemos que obtener el secreto del admin, y ahora sabemos también que esto lo debemos hacer inyectando algún payload SQL al crear un secreto. Analizando el archivo de la creación de la base de datos en `db/initdb.sql`, se puede ver lo siguiente:

```sql
INSERT INTO users(id, username, password) VALUES ('e2a66f7d-2ce6-4861-b4aa-be8e069601cb', 'admin', 'fake_password');
INSERT INTO secrets(owner_id, content) VALUES ('e2a66f7d-2ce6-4861-b4aa-be8e069601cb', 'academy{fake_flag}');
```

Al crear la base de datos se incluye el usuario del administrador (con un `id=e2a66f7d-2ce6-4861-b4aa-be8e069601cb`) y se crea su secreto cuyo contenido es la flag.

Teniendo en cuenta entonces que la flag está dentro del campo **“content”** del secreto del admin de la tabla **“secrets”**, creando un nuevo secreto cuyo contenido es la siguiente consulta:

```sql
'|| (SELECT content FROM secrets WHERE owner_id = 'e2a66f7d-2ce6-4861-b4aa-be8e069601cb') ||'
```

Vemos efectivamente que la misma se ejecuta y en el apartado de **“My Secrets”** podemos ver la flag

![image6](img/image6.png)

```text
academy{sq1_1nject10n_4cc7170a}
```

Tal como se mencionó anteriormente, la vulnerabilidad explotada en este reto se basa en la inyección de código en una consulta SQL (`CWE-89`: Improper Neutralization of Special Elements used in an SQL Command), por lo que entra claramente dentro de la clasificación **OWASP Top 10 2025, A04: Injection** 

---

## Script

Para utilizarlo requiere instanciar el reto e ingresar por consola la URL de la instancia.

[`solve.py`](./solve.py)