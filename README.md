# Captación de clientes sin web — Sevilla

Sistema de 4 agentes de IA (Claude Code) que automatiza la prospección
comercial de un negocio de diseño web local: encuentra negocios en Google
Maps que no tienen página propia, filtra los que son clientes viables de
verdad (no solo "sin web", sino con volumen de reseñas, rating y sector con
ticket suficiente), organiza los resultados en una tabla de seguimiento
comercial, y genera al momento un prototipo de su futura web para enseñar
en la primera visita — el gancho visual que convierte una llamada fría en
una reunión de venta.

Construido como una pipeline encadenable de subagentes, con un script real
contra la API de Google Places (no scraping) y una plantilla HTML
autocontenida que no depende de ningún backend.

## Flujo

1. **buscador-negocios** — llama a `scripts/buscar_negocios.py` (Google
   Places API) para una categoría + zona, y detecta negocios sin campo
   `website` propio. Guarda en `leads/01-bruto-<categoria>-<zona>.csv`.
2. **analista-viabilidad** — lee ese CSV, puntúa cada negocio (0-100) según
   reseñas, rating, sector y tamaño aparente. Guarda en
   `leads/02-puntuado-<categoria>-<zona>.csv`.
3. **organizador-crm** — convierte el CSV puntuado en una tabla de
   seguimiento comercial lista para trabajar. Guarda en
   `leads/03-crm-<categoria>-<zona>.csv`.
4. **generador-prototipo** — toma una fila del CSV final y genera un HTML
   autocontenido a partir de `templates/prototipo.html`, listo para enseñar
   en la visita. Guarda en `prototipos/<slug-negocio>.html`.

## Instalación

1. Clona el repo.
2. Abre la carpeta con Claude Code (`claude` en la terminal, o "Abrir
   carpeta" en la app de escritorio).
3. Instala las dependencias:
