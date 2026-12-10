"""Consulta la TRM oficial y otras tasas de cambio, y las agrega a data/tasas.csv.

Si hay credenciales de SharePoint en las variables de entorno, también sube el CSV.
"""
import datetime
import os
import sys
from pathlib import Path

import requests

RAIZ = Path(__file__).resolve().parent.parent
CSV = RAIZ / "data" / "tasas.csv"

# Monedas adicionales (cuántas unidades de cada una vale 1 USD)
MONEDAS = ["EUR", "MXN", "BRL", "GBP"]
ENCABEZADO = "fecha_consulta,vigencia_trm,trm_cop," + ",".join(f"usd_{m.lower()}" for m in MONEDAS) + "\n"

BOGOTA = datetime.timezone(datetime.timedelta(hours=-5))


def obtener_trm():
    """TRM oficial certificada por la Superfinanciera (datos.gov.co)."""
    r = requests.get(
        "https://www.datos.gov.co/resource/32sa-8pi3.json",
        params={"$order": "vigenciadesde DESC", "$limit": 1},
        timeout=30,
    )
    r.raise_for_status()
    dato = r.json()[0]
    return dato["vigenciadesde"][:10], float(dato["valor"])


def obtener_otras():
    """Tasas de referencia frente al USD (open.er-api.com, sin llave)."""
    r = requests.get("https://open.er-api.com/v6/latest/USD", timeout=30)
    r.raise_for_status()
    rates = r.json()["rates"]
    return [rates[m] for m in MONEDAS]


def main():
    hoy = datetime.datetime.now(BOGOTA).date().isoformat()

    CSV.parent.mkdir(exist_ok=True)
    if not CSV.exists():
        CSV.write_text(ENCABEZADO, encoding="utf-8")

    contenido = CSV.read_text(encoding="utf-8")
    if f"\n{hoy}," in contenido:
        print(f"Ya existe el registro de {hoy}; no se duplica.")
    else:
        vigencia, trm = obtener_trm()
        otras = obtener_otras()
        linea = ",".join([hoy, vigencia, f"{trm:.2f}"] + [str(x) for x in otras]) + "\n"
        with CSV.open("a", encoding="utf-8") as f:
            f.write(linea)
        print("Guardado:", linea.strip())

    # Destino opcional: SharePoint (se activa solo si existen las variables)
    if os.environ.get("SP_HOST"):
        from src.destinos.sharepoint import subir
        subir(CSV)
    else:
        print("SharePoint no configurado; el CSV queda solo en el repo.")


if __name__ == "__main__":
    try:
        main()
    except requests.RequestException as e:
        sys.exit(f"Error consultando la API: {e}")
