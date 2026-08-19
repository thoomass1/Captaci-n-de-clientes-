#!/usr/bin/env python3
"""
analizar_resenas.py

Para un negocio (place_id de Google Places), descarga su ficha completa
(telefono, horario, hasta 5 resenas recientes) para que el agente
investigador-necesidades pueda detectar, a partir del TEXTO de las resenas
y de cómo estan resueltas las de menor nota, posibles necesidades del
negocio (reservas, horario desactualizado, quejas de servicio, etc.) y
cualquier nombre propio que los clientes mencionen (posible dueno/encargado).

No inventa nada: solo expone el texto crudo, la clasificacion la hace el
agente al leerlo.

Uso:
    python3 scripts/analizar_resenas.py <place_id>

Requiere:
    - variable de entorno GOOGLE_MAPS_API_KEY
    - pip install requests
"""

import json
import os
import sys

import requests

DETAILS_URL = "https://maps.googleapis.com/maps/api/place/details/json"


def main():
    if len(sys.argv) < 2:
        print("Uso: python3 scripts/analizar_resenas.py <place_id>")
        sys.exit(1)

    place_id = sys.argv[1]
    api_key = os.environ.get("GOOGLE_MAPS_API_KEY")
    if not api_key:
        print("ERROR: falta la variable de entorno GOOGLE_MAPS_API_KEY")
        sys.exit(1)

    fields = "name,formatted_phone_number,opening_hours,reviews,rating,user_ratings_total"
    params = {"place_id": place_id, "fields": fields, "key": api_key, "language": "es"}
    resp = requests.get(DETAILS_URL, params=params, timeout=15).json()
    result = resp.get("result", {})

    reviews = result.get("reviews", [])
    salida = {
        "nombre": result.get("name", ""),
        "telefono": result.get("formatted_phone_number", ""),
        "horario_google": (result.get("opening_hours", {}) or {}).get("weekday_text", []),
        "rating": result.get("rating", ""),
        "num_resenas_total": result.get("user_ratings_total", ""),
        "resenas_obtenidas": len(reviews),
        "nota_api": "Google Places Details solo devuelve hasta 5 resenas recientes, "
                    "no todas. No incluye respuestas del propietario (eso no esta en "
                    "esta API); si el negocio responde resenas, solo se ve entrando "
                    "manualmente en su ficha de Google.",
        "resenas": [
            {
                "autor": r.get("author_name", ""),
                "rating": r.get("rating", ""),
                "texto": r.get("text", "").replace("\n", " ").strip(),
                "tiempo_relativo": r.get("relative_time_description", ""),
            }
            for r in reviews
        ],
    }

    print(json.dumps(salida, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
