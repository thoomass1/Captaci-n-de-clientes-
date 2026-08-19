# Captación de clientes sin web — Restaurantes y bares de Sevilla

Sistema de 5 agentes de IA (Claude Code) que automatiza la prospección
comercial de un negocio de diseño web local, especializado en
**restaurantes y bares de Sevilla**: encuentra locales de hostelería en
Google Maps que no tienen página propia, filtra los que son clientes
viables de verdad (no solo "sin web", sino con volumen de reseñas y rating
suficiente), investiga en sus reseñas si se puede intuir quién lleva el
negocio y qué necesidad concreta tienen (reservas, carta digital, quejas
recurrentes...), organiza los resultados en una tabla de seguimiento
comercial con ese gancho de venta ya incluido, y genera al momento un
prototipo de su futura web para enseñar en la primera visita.

Construido como una pipeline encadenable de subagentes, con scripts reales
contra la API de Google Places (no scraping) y una plantilla HTML
autocontenida que no depende de ningún backend.

## Flujo

1. **buscador-negocios** — llama a `scripts/buscar_negocios.py` (Google
   Places API) para "restaurantes y bares" + una zona de Sevilla, y detecta
   negocios sin campo `website` propio. Guarda en
   `leads/01-bruto-<categoria>-<zona>.csv`.
2. **analista-viabilidad** — lee ese CSV, puntúa cada negocio (0-100) según
   reseñas, rating y tipo de local, con criterios pensados para hostelería.
   Guarda en `leads/02-puntuado-<categoria>-<zona>.csv`.
3. **investigador-necesidades** (opcional pero recomendado) — llama a
   `scripts/analizar_resenas.py` para leer hasta 5 reseñas recientes de
   cada negocio candidato y detectar, solo si está explícito en el texto,
   un posible propietario/encargado y una necesidad recurrente (ej. "no
   cogen el teléfono para reservar"). Guarda en
   `leads/02b-necesidades-<categoria>-<zona>.csv`.
4. **organizador-crm** — convierte el último CSV disponible en una tabla de
   seguimiento comercial lista para trabajar, con el gancho de venta ya
   resumido en `notas`. Guarda en `leads/03-crm-<categoria>-<zona>.csv`.
5. **generador-prototipo** — toma una fila del CSV final y genera un HTML
   autocontenido a partir de `templates/prototipo.html`, listo para enseñar
   en la visita. Guarda en `prototipos/<slug-negocio>.html`.

## Instalación

1. Clona el repo.
2. Abre la carpeta con Claude Code (`claude` en la terminal, o "Abrir
   carpeta" en la app de escritorio).
3. Instala las dependencias:
