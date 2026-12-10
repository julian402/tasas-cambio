"""Sube un archivo a una biblioteca de SharePoint con Microsoft Graph (app-only).

Variables de entorno: TENANT_ID, CLIENT_ID, CLIENT_SECRET, SP_HOST, SP_SITE, SP_PATH (opcional).
"""
import os
import sys
from pathlib import Path

import requests

GRAPH = "https://graph.microsoft.com/v1.0"


def _token():
    r = requests.post(
        f"https://login.microsoftonline.com/{os.environ['TENANT_ID']}/oauth2/v2.0/token",
        data={
            "client_id": os.environ["CLIENT_ID"],
            "client_secret": os.environ["CLIENT_SECRET"],
            "scope": "https://graph.microsoft.com/.default",
            "grant_type": "client_credentials",
        },
        timeout=30,
    )
    if not r.ok:
        sys.exit(f"Error de autenticación con Microsoft: {r.text}")
    return r.json()["access_token"]


def subir(archivo: Path):
    host = os.environ["SP_HOST"]          # ej: miempresa.sharepoint.com
    site = os.environ["SP_SITE"]          # ej: Finanzas
    ruta = os.environ.get("SP_PATH", "TasasCambio/tasas.csv")

    h = {"Authorization": f"Bearer {_token()}"}

    s = requests.get(f"{GRAPH}/sites/{host}:/sites/{site}", headers=h, timeout=30)
    if not s.ok:
        sys.exit(f"No encontré el sitio ({s.status_code}): {s.text}")

    url = f"{GRAPH}/sites/{s.json()['id']}/drive/root:/{ruta}:/content"
    up = requests.put(url, headers={**h, "Content-Type": "text/csv"},
                      data=archivo.read_bytes(), timeout=60)
    if not up.ok:
        sys.exit(f"Error subiendo a SharePoint ({up.status_code}): {up.text}")
    print(f"Subido a SharePoint: {ruta}")
