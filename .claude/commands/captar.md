---
description: Busca, puntua, investiga (dueño/necesidades) y organiza restaurantes y bares sin web en una zona de Sevilla.
argument-hint: <zona> [categoria opcional, por defecto "restaurantes y bares"]
---

El usuario quiere lanzar la pipeline completa de captacion, especializada
en restaurantes y bares de Sevilla, para: $ARGUMENTS

Interpreta el primer argumento como la zona. Si hay un segundo argumento,
úsalo como categoría concreta (ej. "tapas", "cafeterías"); si no,
usa "restaurantes y bares" por defecto.

Haz esto en orden, esperando a que cada paso termine antes de lanzar el
siguiente:

1. Invoca al subagente `buscador-negocios` con esa categoria y zona.
2. En cuanto tengas el CSV de salida, invoca al subagente
   `analista-viabilidad` pasandole la ruta de ese CSV.
3. En cuanto tengas el CSV puntuado, pregunta al usuario si quiere que
   investigues propietario/necesidades antes de generar el CRM final
   (agente `investigador-necesidades`, consume cuota de la API por cada
   negocio investigado). Si dice que sí, invócalo sobre los negocios de
   tramo ALTA (y MEDIA si lo pide).
4. Invoca al subagente `organizador-crm` pasandole la ruta del último CSV
   disponible (el de investigador-necesidades si se ejecutó, si no el de
   analista-viabilidad).
5. Al terminar, resume para el usuario: cuantos negocios candidatos hay en
   total, cuantos en tramo ALTA, cuantos con una necesidad detectada útil
   como gancho, y los 3 mejores con nombre, telefono y (si la hay) la
   necesidad detectada. Pregunta si quiere que generes ya el prototipo
   (agente `generador-prototipo`) para alguno de ellos.
