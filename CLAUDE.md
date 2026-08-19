# Captación de negocios sin web — Restaurantes y bares de Sevilla

Este proyecto automatiza la búsqueda y captación de restaurantes y bares
locales en Sevilla que no tienen presencia web propia, usando 5 subagentes
encadenados.

## Flujo

1. **buscador-negocios** — llama a `scripts/buscar_negocios.py` (Google Places API)
   para "restaurantes y bares" + una zona de Sevilla, y detecta negocios sin campo
   `website` propio. Guarda en `leads/01-bruto-<categoria>-<zona>.csv`.
2. **analista-viabilidad** — lee ese CSV, puntúa cada negocio (0-100) según
   reseñas, rating y tipo de local (restaurante/bar/cafetería), con
   criterios pensados para hostelería. Guarda en
   `leads/02-puntuado-<categoria>-<zona>.csv`.
3. **investigador-necesidades** — llama a `scripts/analizar_resenas.py`
   (Google Places Details) para leer hasta 5 reseñas recientes de cada
   negocio candidato y detectar, solo si está explícito en el texto, un
   posible nombre de propietario/encargado y una necesidad recurrente (ej.
   "no cogen el teléfono para reservar", "no tienen carta online"). Guarda
   en `leads/02b-necesidades-<categoria>-<zona>.csv`. Es opcional (consume
   más cuota de API) pero da un gancho de venta mucho mejor que ir a ciegas.
4. **organizador-crm** — convierte el último CSV disponible (con o sin
   investigación) en una tabla de seguimiento comercial lista para
   trabajar, con el gancho de venta resumido en `notas`. Guarda en
   `leads/03-crm-<categoria>-<zona>.csv`.
5. **generador-prototipo** — toma una fila del CSV final y genera un HTML
   autocontenido a partir de `templates/prototipo.html`, listo para enseñar
   en la visita. Guarda en `prototipos/<slug-negocio>.html`.

## Cómo lanzarlo

Usa el comando `/captar <zona> [categoría opcional]`, por ejemplo:

```
/captar Triana
/captar "El Arenal" tapas
```

Por defecto la categoría es "restaurantes y bares". Esto invoca en secuencia
`buscador-negocios` → `analista-viabilidad` → (pregunta si investigar
necesidades) → `organizador-crm`. Cuando quieras generar el prototipo de un
negocio concreto de la lista, dile a Claude:
"genera el prototipo para [nombre del negocio] de leads/03-crm-....csv"
y el agente `generador-prototipo` se encargará.

## Requisitos

- Variable de entorno `GOOGLE_MAPS_API_KEY` con una key de Google Places API
  activada (Text Search + Place Details, incluyendo el campo `reviews`).
  Sin esto, ni `buscador-negocios` ni `investigador-necesidades` pueden
  consultar Maps.
- Python 3 con `requests` instalado (`pip install requests`).

## Notas de negocio (importante, no lo pierdas al automatizar)

- El campo `website` de Google Places no es 100% fiable: a veces un negocio
  tiene web pero está mal indexada en su ficha. El script marca como
  "verificar" los casos dudosos (solo tiene un directorio genérico como
  página amarillas/Cylex) en vez de darlos por sin-web directamente.
- No confundir "sin web" con "sin presencia online": un negocio con Instagram
  activo ya tiene algo. Se guarda en columna aparte por si interesa un
  paquete de servicios distinto (ej. solo gestión de redes).
- En hostelería, prioriza en el scoring negocios con volumen alto de
  reseñas y rating decente (indican tráfico real de clientela) sobre
  locales muy nuevos o con muy pocas reseñas.
- El "propietario/encargado" y la "necesidad detectada" que saca
  `investigador-necesidades` vienen exclusivamente del texto de reseñas de
  Google — nunca son un dato confirmado, son una hipótesis para abrir la
  conversación. Si no hay indicio claro en el texto, el agente debe decir
  "no identificado" en vez de inventar. No hay scraping de Instagram ni de
  ninguna otra web en este pipeline — si el CSV apunta a redes sociales del
  negocio, es el usuario quien las revisa a mano si quiere más contexto.
