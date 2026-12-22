# Desarrollo Seguro de Aplicaciones 2026 - Trabajo Final - Writeups CTF

Repositorio con los Writeups correspondientes a los retos resueltos para la entrega del Trabajo Final de la materia Desarrollo Seguro de Aplicaciones.

## Alumno

**Juan Andrés Soldi** (03612/3) - [juanandressoldi@gmail.com](mailto:juanandressoldi@gmail.com)


## Eventos

- **[BSides Algiers 2026](https://bsides.shellmates.club/)** (Usuario: [Juan Andrés Soldi](https://bsides.shellmates.club/users/5515))
- **PicoCTF 2026 (de [CyLab Academy](https://cylabacademy.org/))** (Usuario: [JuanSoldi](https://learn.cylabacademy.org/users/JuanSoldi))


## Writeups y desafíos resueltos

| Reto | Evento | Categoría | Vulnerabilidades (OWASP Top 10) | Writeup |
| :--- | :--- | :--- | :--- | :--- |
| Policies | BSides Algiers 2026 | Forensics | A04:2025 - Cryptographic Failures | [`Writeup`](./BSides_Algiers_2026/Policies/writeup.md) |
| Polyglot | BSides Algiers 2026 | Misc | N/A | [`Writeup`](./BSides_Algiers_2026/Polyglot/writeup.md) |
| Sing the Access | BSides Algiers 2026 | Web | A01:2025 - Broken Access Control | [`Writeup`](./BSides_Algiers_2026/Sing_the_Access/writeup.md) |
| Hashgate | PicoCTF 2026 | Web | A01:2025 - Broken Access Control | [`Writeup`](./PicoCTF_2026/Hashgate/writeup.md) |
| Secret Box | PicoCTF 2026 | Web | A05:2025 - Injection | [`Writeup`](./PicoCTF_2026/Secret_Box/writeup.md) |
| ORDER ORDER | PicoCTF 2026 | Web | A05:2025 - Injection | [`Writeup`](./PicoCTF_2026/ORDER_ORDER/writeup.md) |

---

## Estructura del repositorio

Cada evento tiene su carpeta donde se encuentran las subcarpetas con sus retos correspondientes. Cada subcarpeta de cada reto posee:

- `writeup.md`: explicación de la resolución.
- `img/`: imágenes utilizadas en la explicación.
- `solve.py`: script para automatizar la resolución.
- `adjuntos/`: archivos que brinda el reto en caso de que corresponda.