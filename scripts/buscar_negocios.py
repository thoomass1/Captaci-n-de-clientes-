#!/usr/bin/env python3
"""
buscar_negocios.py

Busca negocios de una categoria en una zona de Sevilla via Google Places API
(Text Search + Place Details) y detecta cuales no tienen web propia.

Uso:
    python3 scripts/buscar_negocios.py "peluquerias" "Triana, Sevilla"

Requiere:
    - variable de entorno GOOGLE_MAPS_API_KEY
    - pip install requests
"""

import csv
import os
import sys
import time
from urllib.parse import quote

import requests

TEXT_SEARCH_URL = "https://maps.googleapis.com/maps/api/place/textsearch/json"
DETAILS_URL = "https://maps.googleapis.com/maps/api/place/details/json"

GENERIC_DIRECTORIES = [
    "paginasamarillas.es",
    "cylex", "guialocal", "yelp.", "trustpilot",
    "foursquare", "tripadvisor", "facebook.com", "instagram.com",
]


def slugify(text):
    import unicodedata
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = text.lower().strip()
    out = []
    for ch in text:
        out.append(ch if ch.isalnum() else "-")
    slug = "".join(out)
    while "--" in slug:
        slug = slug.replace("--", "-")
    return slug.strip("-")[:40]


def classify_website(website):
    """Devuelve: 'sin_web' | 'solo_redes' | 'directorio_generico' | 'tiene_web'"""
    if not website:
        return "sin_web"
    w = website.lower()
    if "facebook.com" in w or "instagram.com" in w:
        return "solo_redes"
    for d in GENERIC_DIRECTORIES:
        if d in w and d not in ("facebook.com", "instagram.com"):
            return "directorio_generico"
    return "tiene_web"


def text_search(query, api_key):
    places = []
    params = {"query": query, "key": api_key, "language": "es", "region": "es"}
    while True:
        resp = requests.get(TEXT_SEARCH_URL, params=params, timeout=15).json()
        places.extend(resp.get("results", []))
        token = resp.get("next_page_token")
        if not token or len(places) >= 60:
            break
        time.sleep(2)  # Google requiere un pequeno delay antes de usar el token
        params = {"pagetoken": token, "key": api_key}
    return places


def get_details(place_id, api_key):
    fields = "name,formatted_address,formatted_phone_number,international_phone_number,website,rating,user_ratings_total,opening_hours,types"
    params = {"place_id": place_id, "fields": fields, "key": api_key, "language": "es"}
    resp = requests.get(DETAILS_URL, params=params, timeout=15).json()
    return resp.get("result", {})


def main():
    if len(sys.argv) < 3:
        print('Uso: python3 buscar_negocios.py "<categoria>" "<zona>"')
        sys.exit(1)

    categoria = sys.argv[1]
    zona = sys.argv[2]

    api_key = os.environ.get("GOOGLE_MAPS_API_KEY")
    if not api_key:
        print("ERROR: falta la variable de entorno GOOGLE_MAPS_API_KEY")
        sys.exit(1)

    query = f"{categoria} en {zona}"
    print(f"Buscando: {query}")
    results = text_search(query, api_key)
    print(f"Encontrados {len(results)} resultados en Text Search. Consultando detalles...")

    rows = []
    for i, place in enumerate(results):
        place_id = place.get("place_id")
        if not place_id:
            continue
        details = get_details(place_id, api_key)
        website = details.get("website", "")
        estado_web = classify_website(website)

        rows.append({
            "nombre": details.get("name", place.get("name", "")),
            "categoria_buscada": categoria,
            "zona": zona,
            "direccion": details.get("formatted_address", ""),
            "telefono": details.get("formatted_phone_number", ""),
            "rating": details.get("rating", ""),
            "num_resenas": details.get("user_ratings_total", ""),
            "website": website,
            "estado_web": estado_web,
            "tipos": ";".join(details.get("types", [])),
            "place_id": place_id,
        })
        print(f"  [{i+1}/{len(results)}] {rows[-1]['nombre']} -> {estado_web}")
        time.sleep(0.2)  # cuota de la API

    os.makedirs("leads", exist_ok=True)
    slug_cat = slugify(categoria)
    slug_zona = slugify(zona)
    out_path = f"leads/01-bruto-{slug_cat}-{slug_zona}.csv"

    fieldnames = ["nombre", "categoria_buscada", "zona", "direccion", "telefono",
                  "rating", "num_resenas", "website", "estado_web", "tipos", "place_id"]
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    candidatos = [r for r in rows if r["estado_web"] in ("sin_web", "directorio_generico")]
    print(f"\nGuardado: {out_path}")
    print(f"Total: {len(rows)} negocios | Candidatos (sin web o solo directorio): {len(candidatos)}")


if __name__ == "__main__":
    main()
