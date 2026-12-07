# NOTICIAS - VALORANT

Noticias de VALORANT publicadas por **EON ESPORTS** en [eon.fans](https://eon.fans/noticias/).

Este repositorio es un espejo público de esas noticias y se actualiza automáticamente todos los días.

Sitio: https://eon.fans/noticias/

## Contenido

- `src/content/noticias/`: cada nota en formato Markdown (`.md`), con su título, fecha, fuente, región e imagen en el encabezado.
- `src/assets/noticias/`: las imágenes de las notas.

Se mantiene la misma estructura de carpetas que en el sitio, así que la ruta `imagen: "../../assets/noticias/..."` de cada nota funciona sin cambios.

Solo se copian las notas publicadas en eon.fans. No se incluyen borradores ni otros archivos del sitio.

## Sincronización

El workflow `.github/workflows/sync-noticias.yml` revisa una vez por día el repositorio privado de eon.fans, copia las notas publicadas con sus imágenes y hace commit solo si hubo cambios. También se puede ejecutar a mano desde la pestaña **Actions**.

## Licencia

© EON ESPORTS — https://eon.fans

Este contenido se distribuye bajo la licencia [Creative Commons Atribución 4.0 Internacional (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). Podés compartirlo y adaptarlo siempre que des el crédito correspondiente, enlaces la licencia e indiques si hiciste cambios. El texto legal completo está en el archivo [LICENSE](LICENSE).
