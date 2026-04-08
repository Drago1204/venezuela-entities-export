import json
import time
from pathlib import Path
from typing import Any, Dict, List

import requests

BASE_URL = "https://apisegen.apn.gob.ve/api/v1"
TOKEN = "AQUI TU TOKEN"
REQUEST_TIMEOUT = 30
SLEEP_BETWEEN_REQUESTS = 0.15
OUTPUT_DIR = Path("output/venezuela_entities")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

session = requests.Session()
session.headers.update(
    {"Accept": "application/json", "User-Agent": "venezuela-entities-export/1.1"}
)

request_count = 0
started_at = time.time()


def elapsed() -> str:
    seconds = int(time.time() - started_at)
    mins, secs = divmod(seconds, 60)
    hours, mins = divmod(mins, 60)
    if hours:
        return f"{hours:02d}:{mins:02d}:{secs:02d}"
    return f"{mins:02d}:{secs:02d}"


def fetch(endpoint: str, params: Dict[str, Any]) -> List[Dict[str, Any]]:
    global request_count
    query = {"token": TOKEN, **params}
    url = f"{BASE_URL}/{endpoint}"
    request_count += 1
    print(
        f"[{elapsed()}] Request #{request_count}: GET {endpoint} params={params}",
        flush=True,
    )
    response = session.get(url, params=query, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    payload = response.json()
    if payload.get("code") != 200:
        raise RuntimeError(f"API error in {endpoint}: {payload}")
    data = payload.get("data")
    if not isinstance(data, list):
        raise RuntimeError(f"Unexpected response format in {endpoint}: {payload}")
    print(f"[{elapsed()}]   -> {len(data)} registros", flush=True)
    time.sleep(SLEEP_BETWEEN_REQUESTS)
    return data


def save_json(filename: str, data: Any) -> None:
    path = OUTPUT_DIR / filename
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"[{elapsed()}] Guardado: {path}", flush=True)


def main() -> None:
    if TOKEN == "COLOCA_AQUI_TU_TOKEN" or not TOKEN.strip():
        raise RuntimeError(
            "Debes colocar tu token en la variable TOKEN antes de ejecutar el script."
        )

    print(f"[{elapsed()}] Iniciando exportación...", flush=True)

    states: List[Dict[str, Any]] = []
    municipalities: List[Dict[str, Any]] = []
    parishes: List[Dict[str, Any]] = []
    communities: List[Dict[str, Any]] = []

    debug_map = {
        "states": {},
        "municipalities": {},
        "parishes": {},
        "communities": {},
    }

    state_id = 1
    municipality_id = 1
    parish_id = 1
    community_id = 1

    states_api = fetch("listadoEntidad", {})
    print(f"[{elapsed()}] Total de estados a procesar: {len(states_api)}", flush=True)

    for state_index, state in enumerate(states_api, start=1):
        state_code = str(state["cod_entidad_ine"]).zfill(2)
        state_name = str(state["entidad_ine"]).strip()
        print(
            f"[{elapsed()}] Procesando estado {state_index}/{len(states_api)}: {state_name} ({state_code})",
            flush=True,
        )

        current_state = {
            "id": state_id,
            "name": state_name,
        }
        states.append(current_state)
        debug_map["states"][state_code] = {
            "id": state_id,
            "name": state_name,
        }

        municipalities_api = fetch("listadoMunicipio", {"codEntidad": state_code})
        print(
            f"[{elapsed()}]   Municipios encontrados en {state_name}: {len(municipalities_api)}",
            flush=True,
        )

        for municipality_index, municipality in enumerate(municipalities_api, start=1):
            municipality_code = str(municipality["cod_municipio_ine"]).zfill(2)
            municipality_name = str(municipality["municipio_ine"]).strip()
            print(
                f"[{elapsed()}]   Procesando municipio {municipality_index}/{len(municipalities_api)}: "
                f"{municipality_name} ({state_code}-{municipality_code})",
                flush=True,
            )

            current_municipality = {
                "id": municipality_id,
                "entity_id": state_id,
                "name": municipality_name,
            }
            municipalities.append(current_municipality)
            municipality_key = f"{state_code}:{municipality_code}"
            debug_map["municipalities"][municipality_key] = {
                "id": municipality_id,
                "entity_id": state_id,
                "name": municipality_name,
            }

            parishes_api = fetch(
                "listadoParroquia",
                {"codEntidad": state_code, "codMunicipio": municipality_code},
            )
            print(
                f"[{elapsed()}]     Parroquias encontradas: {len(parishes_api)}",
                flush=True,
            )

            for parish_index, parish in enumerate(parishes_api, start=1):
                parish_code = str(parish["cod_parroquia_ine"]).zfill(2)
                parish_name = str(parish["parroquia_ine"]).strip()
                print(
                    f"[{elapsed()}]     Procesando parroquia {parish_index}/{len(parishes_api)}: "
                    f"{parish_name} ({state_code}-{municipality_code}-{parish_code})",
                    flush=True,
                )

                current_parish = {
                    "id": parish_id,
                    "entity2_id": municipality_id,
                    "name": parish_name,
                }
                parishes.append(current_parish)
                parish_key = f"{state_code}:{municipality_code}:{parish_code}"
                debug_map["parishes"][parish_key] = {
                    "id": parish_id,
                    "entity2_id": municipality_id,
                    "name": parish_name,
                }

                communities_api = fetch(
                    "listadoComunidad",
                    {
                        "codEntidad": state_code,
                        "codMunicipio": municipality_code,
                        "codParroquia": parish_code,
                    },
                )
                print(
                    f"[{elapsed()}]       Comunidades encontradas: {len(communities_api)}",
                    flush=True,
                )

                for community in communities_api:
                    community_code = str(community["id_comunidad_ine"]).strip()
                    community_name = str(community["nombre_comunidad"]).strip()

                    current_community = {
                        "id": community_id,
                        "entity3_id": parish_id,
                        "name": community_name,
                    }
                    communities.append(current_community)
                    community_key = f"{state_code}:{municipality_code}:{parish_code}:{community_code}"
                    debug_map["communities"][community_key] = {
                        "id": community_id,
                        "entity3_id": parish_id,
                        "name": community_name,
                    }
                    community_id += 1

                parish_id += 1

            municipality_id += 1

        print(
            f"[{elapsed()}] Estado completado: {state_name} | "
            f"acumulados -> states={len(states)}, municipalities={len(municipalities)}, "
            f"parishes={len(parishes)}, communities={len(communities)}",
            flush=True,
        )
        state_id += 1

    save_json("states.json", states)
    save_json("municipalities.json", municipalities)
    save_json("parishes.json", parishes)
    save_json("communities.json", communities)
    save_json("debug_mappings.json", debug_map)

    summary = {
        "states": len(states),
        "municipalities": len(municipalities),
        "parishes": len(parishes),
        "communities": len(communities),
        "requests": request_count,
        "elapsed": elapsed(),
    }
    save_json("summary.json", summary)

    print(f"[{elapsed()}] Exportación completada con éxito", flush=True)
    print(json.dumps(summary, ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    main()
