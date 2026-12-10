# tasas-cambio

Consulta todos los días a las 5:45 a.m. (hora Bogotá) la **TRM oficial** (datos.gov.co / Superfinanciera)
y tasas de referencia USD→EUR, MXN, BRL y GBP (open.er-api.com), y las guarda en `data/tasas.csv`.

Opcionalmente sube el CSV a SharePoint si se configuran los secretos.

## Estructura

```
.github/workflows/tasas.yml   # programación diaria en GitHub Actions
src/tasas.py                  # consulta las APIs y escribe el CSV
src/destinos/sharepoint.py    # subida opcional a SharePoint (Microsoft Graph)
data/tasas.csv                # histórico (lo crea el script)
```

## Correr en local

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m src.tasas
```

## Activar SharePoint (opcional)

Crear en *Settings → Secrets and variables → Actions* los secretos:
`TENANT_ID`, `CLIENT_ID`, `CLIENT_SECRET`, `SP_HOST`, `SP_SITE`.
Si no existen, el flujo solo guarda el CSV en el repo.

## Agregar monedas

Editar la lista `MONEDAS` en `src/tasas.py` (códigos ISO, p. ej. `"JPY"`).
Si cambias las monedas después de tener datos, renombra o borra `data/tasas.csv` para que el encabezado coincida.
