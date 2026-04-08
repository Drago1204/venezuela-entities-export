# Exportador de Entidades Geográficas de Venezuela

Script en Python para extraer entidades geográficas de Venezuela desde la API de División Político Territorial y de Población.

Fuente oficial:
https://apisegen.apn.gob.ve/api-division-politico-territorial-y-de-poblacion/

## Que hace

El script recorre de forma jerárquica:

1. Estados
2. Municipios (por estado)
3. Parroquias (por municipio)
4. Comunidades (por parroquia)

Luego guarda todo en archivos JSON dentro de `output/venezuela_entities/`.

## Requisitos

- Python 3.9 o superior (recomendado)
- Dependencia de Python:
  - `requests`

Instalación de dependencia:

```bash
pip install requests
```

## Configuración

Edita la variable `TOKEN` en el archivo `venezuela_entities_export.py` con tu token de acceso:

```python
TOKEN = "TU_TOKEN_AQUI"
```

## Ejecución

Desde la raíz del proyecto:

```bash
python venezuela_entities_export.py
```

Durante la ejecución se imprimen logs de progreso con:

- Número de request
- Endpoint consultado
- Cantidad de registros obtenidos
- Tiempo transcurrido

## Endpoints usados

Base URL:

- `https://apisegen.apn.gob.ve/api/v1`

Rutas que consume el script:

- `listadoEntidad`
- `listadoMunicipio`
- `listadoParroquia`
- `listadoComunidad`

## Estructura de salida

El script genera:

- `output/venezuela_entities/states.json`
- `output/venezuela_entities/municipalities.json`
- `output/venezuela_entities/parishes.json`
- `output/venezuela_entities/communities.json`
- `output/venezuela_entities/debug_mappings.json`
- `output/venezuela_entities/summary.json`

## Relacion entre archivos

- `states.json`: lista de estados con IDs internos.
- `municipalities.json`: cada municipio referencia su estado mediante `entity_id`.
- `parishes.json`: cada parroquia referencia su municipio mediante `entity2_id`.
- `communities.json`: cada comunidad referencia su parroquia mediante `entity3_id`.
- `debug_mappings.json`: mapa auxiliar de codigos API -> IDs internos.
- `summary.json`: resumen final (totales, requests y tiempo de ejecución).

## Ejemplo de resumen

`summary.json` contiene una estructura similar a:

```json
{
  "states": 24,
  "municipalities": 335,
  "parishes": 1136,
  "communities": 12345,
  "requests": 1496,
  "elapsed": "12:34"
}
```

## Manejo de errores

El script detiene la ejecución si ocurre alguno de estos casos:

- Respuesta HTTP con error
- Respuesta con `code` distinto de `200`
- Formato inesperado en el campo `data`

## Notas

- Hay una pausa corta entre requests (`SLEEP_BETWEEN_REQUESTS`) para evitar saturar el servicio.
- El directorio de salida se crea automáticamente si no existe.
