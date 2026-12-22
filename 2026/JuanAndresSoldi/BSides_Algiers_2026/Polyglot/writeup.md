# POLYGLOT

## Descripción

> *"You put "polyglot programmer" on your CV. Time to prove it."*

* **Categoría:** Misc

* **Autor:** `t4k1`

* **Archivos adjuntos:** [`server.py`](./adjuntos/server.py)

* **Enlace:** <https://bsides.shellmates.club/challenges#Polyglot-99>

---

## Resolución

Al ingresar al desafío, se puede ver que brinda un único archivo llamado `server.py`. Si se ejecuta este script desde la consola, se ve lo siguiente:

![image1](img/image1.png)

Analizando además el código dentro de `server.py`, queda claro el comportamiento del mismo. En cada conexión se genera un token aleatorio y el servidor recibe un archivo codificado en Base64 (máximo 4096 bytes) que debe ingresarse en una sola línea.

El archivo introducido se ejecuta con cuatro intérpretes distintos pasándole el token generado. En el código, `LANGS` define el nombre, el comando, la descripción y la función que calcula la salida esperada para cada lenguaje:

```python
LANGS = [
    ("python3", ["python3"], "reversed",  lambda t: t[::-1]),
    ("node",    ["node"],    "uppercase", lambda t: t.upper()),
    ("ruby",    ["ruby"],    "twice",     lambda t: t * 2),
    ("bash",    ["bash"],    "length",    lambda t: str(len(t))),
]
```

Esto mismo lo que muestra por consola el servidor tal como se ve en la primer captura. Con esto podemos ver que, para obtener la flag, el **mismo archivo** debe comportarse distinto según qué intérprete lo ejecute y devolver la salida exacta esperada:

- `python3` → el token invertido (`reversed`)
- `node` → el token en mayúsculas (`uppercase`)
- `ruby` → el token repetido dos veces (`twice`)
- `bash` → la longitud del token (`length`)

Si los cuatro intérpretes pasan la comparación, lee y nos imprime `flag.txt`

```python
if ok:
    with open("/flag.txt") as f:
        say("[+] Everyone understood you: " + f.read().strip())
else:
    say("[-] Not everyone understood you. Try again.")
```

Para poder entonces obtener la flag, es necesario crear un script que permita que cada intérprete pueda ejecutarlo de forma de obtener la salida esperada para dicho lenguaje. Luego de diversas pruebas, se logró construir el siguiente código que permite cumplir con todas las condiciones:

```text
'\'\
; read t; echo ${#t}; exit; #\
';
eval(["console.log(require('fs').readFileSync(0,'utf8').trim().toUpperCase())","","\"\"\"\n\"\nputs gets.chomp*2#\"\"\" and print(input()[::-1])"][(-1)%2+1])
```

**FUNCIONAMIENTO:**

En cuanto a **Bash**, por un lado, la primera línea cierra las comillas simples dejando la barra invertida (`'\'\`), mientras que la segunda ejecuta `; read t; echo ${#t}; exit;`, leyendo el token por `stdin` e imprimiendo su longitud (`16`). Al llegar al `eval` bash se encuentra con un error de sintaxis. Es importante tener en cuenta que en el código implementado en `server.py`, `stderr` se descarta (`stderr=subprocess.DEVNULL`), lo cual quiere decir que cualquier mensaje de error o warning que tire un intérprete (como en este caso de bash encontrándose con una línea pensada para otro lenguaje) no hace fallar la validación (el error se ignora y bash termina). Esto es importante para la construcción del archivo.

**Node, Ruby y Python** ignoran este bloque inicial se evalúa simplemente como un string literal inocuo terminado en `;`, y llegan a la línea de `eval([...][(-1)%2+1])`. Aquí se aprovecha la diferencia de comportamiento del operador módulo (`%`) con números negativos de **Node**. En él, `(-1) % 2` da `-1`, por lo que `(-1) % 2 + 1 = 0`, ejecutando el primer elemento del arreglo:

```javascript
console.log(require('fs').readFileSync(0,'utf8').trim().toUpperCase())
```

Por otra parte, en **Python** y **Ruby**, `(-1) % 2` da `1`, por lo que `(-1) % 2 + 1 = 2`, seleccionando el tercer elemento del arreglo. Dentro de ese tercer elemento se usan comillas triples y simples para realizar la diferenciación entre ambos intérpretes. Lo que ambos evaluan es:

```python
""" "puts gets.chomp*2#""" and print(input()[::-1])
```

**Python** soporta strings multilínea con comillas triples (`"""..."""`), así que toma todo el bloque desde el primer `"""` hasta el último `"""` como un único string no vacío (o sea, que es `True`), y luego evalúa la segunda parte del `and`. Por lo que **Python** termina ejecutando:

```python
print(input()[::-1])
```

**Ruby**, por su parte, no tiene strings multilínea con comillas triples, `"""` tres comillas dobles seguidas son un string vacío (`""`) seguido de la apertura de otro string, que se cierra también de inmediato ya que el próximo caracter es también otras comillas. Después de ese cierre, recién ahí empieza el código normal, y el `#` comenta todo el resto de la línea. Por lo tanto, lo que termina realmente ejecutando es simplemente:

```ruby
puts gets.chomp*2
```

Yendo entonces a la instanciación remota del servidor, al crear la instancia la pagina brindó el siguiente código para conectarse a la misma, dando el `Host` y `Port` correspondientes:

```bash
ncat --ssl-verify 921jjhw6ucrbiezc1kvkpc-misc-polyglot.instances.bsides.shellmates.club 443
```

Se visualiza el mismo menú que en la primer captura (con otro token)

![image2](img/image2.png)

Ingresando como archivo el código construido anteriormente codificado en Base64 se obtiene:

![image3](img/image3.png)

Se puede ver que los cuatro intérpretes validan el token, ejecutan su función correctamente y el servidor devuelve la flag:

```text
shellmates{0n3_f1l3_f0ur_t0ngu3s_r34l_p0lygl0t}
```

En este reto no hay una vulnerabilidad clásica que se esté explotando, el servidor está diseñado intencionalmente como un **sandbox** para probar un archivo válido en varios lenguajes. Aunque en aplicaciones reales un archivo `polyglot` se puede usar para evadir controles de seguridad y explotar efectivamente una vulnerabilidad, este caso en particular no se relaciona con ningun exploit de **OWASP**. 

---

## Script

Solicita el `Host` y `Port` donde se está ejecutando la instancia del reto. Para no depender del servidor del evento de BSides, el mismo puede desplegarse local haciendo uso del archivo `server.py` que brinda el reto:

```bash
sudo socat TCP-LISTEN:1337,reuseaddr,fork EXEC:"python3 server.py"
```

Hay que tener en cuenta que si se despliega el reto de forma local no se obtendrá la flag, ya que no existe el archivo que la contiene. Sí se podrá corroborar que el `polyglot` supera las cuatro pruebas.

[`solve.py`](./solve.py)