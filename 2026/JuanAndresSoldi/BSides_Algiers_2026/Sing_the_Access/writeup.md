# SING THE ACCESS

## Descripción

> *"whoever keeps uploading the company presentations to random online converters please stop"*

* **Categoría:** Web

* **Autor:** `bl0rph`

* **Archivos adjuntos:** [`dist.zip`](./adjuntos/dist.zip)

* **Enlace:** <https://bsides.shellmates.club/challenges#Sing%20the%20Access-68>

---

## Resolución

Este desafío trata de un reto de caja blanca (*whitebox*) en el que se tiene una aplicación web dedicada a la gestión y trabajo con documentos de presentaciones (`ODP`/`PPTX`), los cuales se pueden subir, convertir y descargar. Se dispone del código fuente en el directorio de trabajo.

Para iniciar el análisis, se montó primero el desafío de forma local a través de un contenedor con **Docker**.

En un primer acceso, se nos muestra una página para iniciar sesión. Por defecto ya tenemos credenciales para ingresar a la cuenta de **“Yacine Boukhalfa”**, tal como se puede ver en la página **“Home”** una vez se inicia sesión.

![image1](img/image1.png)

![image2](img/image2.png)

En esta primera sección se pueden visualizar algunos archivos de presentaciones (`ODP`/`PPTX`).

Dentro del apartado de documentos se pueden ver nuevamente estos mismos archivos, dentro de una sección **“Library”** en la que se puede ingresar sin problema a cada uno de ellos. Sin embargo, aquí también se puede ver que en la parte inferior aparece otro archivo llamado **“Bureau closed session”**. Tal como lo explica el texto de la propia página, el mismo posee una visibilidad restringida y sólo su dueño (**“Sarah Meziane”**) lo puede abrir, descargar o convertir.

![image3](img/image3.png)

Si quiero acceder al mismo copiando el id del documento que se ve debajo de su nombre en la captura y pegándolo dentro de la URL (`/documents/doc_w6dq9ma7u27a`) se puede ver que efectivamente no podemos acceder (**Error 403 FORBIDDEN**).

![image4](img/image4.png)

Este documento es de interés para la obtención de la flag, ya que analizando el código fuente que se nos brinda en el desafío para tener una idea de donde puede ubicarse la misma, se encontró la siguiente línea en el archivo `app/config.py`:

```python
COPY_WATERMARK = _watermark("GW_FLAG", "flag.txt", "GW-WATERMARK-UNSET-LOCAL-BUILD")
```

Volviendo a buscar en el código, esta watermark se utiliza en el archivo `app/seed.py`, donde se crea el espacio de trabajo y las presentaciones que se ven al ingresar a la página. La watermark se utiliza en uno de los slides de la función `_bureau_closed_session()`, a través de la cual se crea el documento con dicho nombre:

```python
Slide(
    title="Document control",
    bullets=[
        "Classification: bureau only, sharing disabled in Ghostwriter",
        f"Copy watermark: {config.COPY_WATERMARK}",
        "Delete your local copy after the meeting",
    ],
    notes="The watermark tells us which copy leaked, if one does.",
),
```

Por lo tanto, se concluye que para obtener la flag se debe encontrar alguna forma de acceder a este documento restringido.

Siguiendo el análisis de la página, yendo a la pestaña de conversiones, se puede ver que en la misma se pueden convertir y descargar presentaciones pasándolas de formato `OPD` a `PPTX` o viceversa.

![image5](img/image5.png)

Para realizar una conversión, se selecciona el documento, el formato de salida, y se inicia con el botón **START**. Con eso se encola un trabajo (*Job*).

![image6](img/image6.png)

Si se ingresa al *Job* se pueden ver los detalles de la conversión y obtener el archivo convertido con el botón **GET**.

![image7](img/image7.png)

Tanto los archivos `PPTX` como los `ODP` son una serie de archivos `XML` empaquetados dentro de un `ZIP`. La explotación de este reto se basa en la vulnerabilidad **“XML external entity (XEE) injection”**. En este caso el objetivo es crear un archivo (`OPD`/`PPTX`) e intentar inyectar una referencia a un archivo que nos permita obtener la flag.

Utilizando DevTools en el navegador, se puede ver que al realizar una conversión y encolar un *Job* se realiza una petición a `api/conversions`.

![image8](img/image8.png)

Teniendo en cuenta esto y volviendo al análisis del código fuente, dentro de `app/api/conversions.py` en el endpoint de `POST` se realiza el “request” de la conversión. La conversión la realiza un worker (`app/worker`), donde `runner.py` es el bucle principal, el cual toma trabajos pendientes, convierte el archivo de origen, sube el resultado y lo registra. El mismo se vale también de `resolver.py`, encargado de resolver referencias externas (IRIs) a recursos (imágenes, audio, etc.) que el archivo utilice. Las referencias se resuelven de forma relativa al directorio del worker (`/srv/worker`). Aunque el código intenta restringir las rutas a dicho directorio (el conversor solo puede resolver referencias dentro de `/srv/worker`), se pueden referenciar cualquier archivo interno que se encuentre allí. Por lo tanto, cualquier ataque que se quiera hacer está entonces limitado a él. Teniendo esto en cuenta, se procede a inspeccionar, dentro del contenedor, qué archivos están presentes en `/srv/worker`:

![image9](img/image9.png)

Dentro de ellos destaca un archivo de registro `/var/log/conversion.log`, ya que analizando su contenido se encontró lo siguiente:

![image10](img/image10.png)

El registro contiene una línea de un *Job* iniciado por **`s.meziane`** en el que se realiza una conversión del archivo **“Bureau closed session”**, que es el que resulta de interés para obtener la flag.

Contando ahora con el `Job ID`, entra en juego entonces la otra vulnerabilidad que posee este reto, que es la falta de control de acceso (**IDOR**) en los resultados de las conversiones. En `app/api/conversions.py`, se puede comprobar que al obtener el resultado de una conversión (`GET /api/conversions/<job_id>/result`), se obtiene el usuario actual, se busca el *Job* en la base de datos, luego busca el resultado asociado a dicho *Job* y se devuelve directamente al usuario. En ningún momento se compara el usuario actual con el dueño del *Job*, no se valida que el recurso efectivamente pertenezca a quien lo está solicitando.

Entonces, efectivamente al efectuar el `GET` con el `Job ID` obtenido, se descarga el documento que nos interesa.

![image11](img/image11.png)

Ya con esto se puede salir de esta prueba dentro del contenedor y pasar a la explotación efectiva dentro de la web del CTF, por lo que se inicia una instancia del reto para obtener la URL. Dicha explotación se basa en un archivo `OPD` que permita apuntar al `conversion.log` mencionado anteriormente. Se aprovecha uno de los archivos `OPD` que ya están en la página, por ejemplo, se descarga **“Workshop attendance review”**.

![image12](img/image12.png)

Una vez descargado se extrae para obtener los `XML` que lo componen.

![image13](img/image13.png)

Y se edita su contenido (`content.xml`) para añadir la referencia al log de conversión:

```xml
<draw:image xlink:href="/var/log/conversion.log" xlink:type="simple" xlink:show="embed" xlink:actuate="onLoad"/>
```

Luego de esto se reconstruye el `OPD` y se sube a la página, tal como se puede ver ahora aparece un nuevo documento en la librería:

![image14](img/image14.png)

Se realiza la conversión a `PPTX`

![image15](img/image15.png)

Y se descarga el resultado.

![image16](img/image16.png)

Luego el mismo se descomprime, y se puede ver que aparece el archivo `conversion.log` en `ppt/media`.

![image17](img/image17.png)

Nuevamente, si nos fijamos en el `conversion.log` volvemos a encontrar el `Job ID` de la conversión de **“Bureau closed session”**.

![image18](img/image18.png)

Realizando el `GET` de `/api/conversions/job_gpim6gt72y9i/result`, se descarga automáticamente el archivo, y en la quinta diapositiva se puede ver lo siguiente:

![image19](img/image19.png)

Por lo que se obtiene la flag:

```text
shellmates{GH0STWR1T3R_SA1D_Y0UR_D0CUM3NTS_W3R3_C0NF1D3NT1AL}
```

Las vulnerabilidades, entonces, se basan en primer lugar en la lectura de ficheros del worker mediante referencias `ODP` (`CWE-22` Path Traversal), donde las referencias de recursos del documento no se validan, y en segundo término la descarga cruzada de artefactos (**IDOR**, `CWE-639`), donde el endpoint entrega el resultado de conversión de un *Job* ajeno a cualquier usuario autenticado. Ambas entran dentro de la categoría **OWASP Top 10 2025, A01: Broken Access Control**.

Es necesario aclarar que si se despliega el reto de forma local se obtendrá el mismo resultado, solamente que en **“Bureau closed session”** obviamente no se encontrará flag, ya que es únicamente obtenible resolviendo el reto instanciado en el servidor de BSides.

---

## Script

El script requiere instanciar el reto y solicita ingresar la URL donde se ejecuta. Para automatizar la resolución descarga, en la carpeta donde se ejecuta, el archivo **“Bureau closed session”** bajo el nombre `archivo_objetivo.pptx`. De allí se puede obtener la flag yendo a la última diapositiva de ese archivo generado. Es importante aclarar que el script utiliza un archivo malicioso ya generado llamado [`presentacion.odp`](./presentacion.odp). El mismo se encuentra subido en la carpeta de este desafío y debe colocarse en la misma carpeta que el solver al ejecutarlo, de forma que este último funcione correctamente. 

[`solve.py`](./solve.py)