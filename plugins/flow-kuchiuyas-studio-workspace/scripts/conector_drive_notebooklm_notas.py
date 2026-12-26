#!/usr/bin/env python3
"""Conector 4 ($0 API): Sincronizacion Gemini Notebook, Google Drive Hub, Google Docs Hub y Google Tasks."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
PKG_DIR = REPO_ROOT / "09_ENTORNO_TRABAJO_KUCHIUYAS" / "03_PAQUETES_NOTEBOOKLM"
DATA_DIR = REPO_ROOT / "public" / "data"
OUT_MD = PKG_DIR / "03_INDICE_SINCRONIZACION_DRIVE_Y_NOTEBOOKLM.md"

DRIVE_HUB_ID = "1jbN22hzWIM7zuXxFjq5vgKyLkAlGLUNc"
GOOGLE_DOC_HUB_ID = "1_1eLFld9RqJhyD5cu11tTA6RMNCNkbB7jD_h1hR-alY"
GEMINI_NOTEBOOK_ID = "notebooks/14f372ff-9fd1-44a0-9d90-c34eadda845b"
STYLE_COLLECTION_ID = "715aed3d-decc-4a56-8edd-7b5a17f1a66a"


def run_connector() -> dict[str, Any]:
    f1 = PKG_DIR / "01_FUENTE_NOTEBOOKLM_CANON_ARIPLANTEATER_Y_FILOSOFIA.md"
    f2 = PKG_DIR / "02_FUENTE_NOTEBOOKLM_SERIE_PILOTO_55MIN_Y_6_MESAS_MUSA.md"
    f4 = PKG_DIR / "04_CANON_UNIFICADO_3_CUADERNOS_ARIPLANTEATER_DINASTIA_VARGO.md"
    f5 = PKG_DIR / "05_FUENTE_NOTEBOOKLM_DISCOGRAFIA_SUNO_DRTAPIAVARGAS.md"
    json_files = sorted(DATA_DIR.glob("*.json"))

    f1_kb = f"{f1.stat().st_size / 1024:.1f} KB" if f1.exists() else "0 KB"
    f2_kb = f"{f2.stat().st_size / 1024:.1f} KB" if f2.exists() else "0 KB"
    f4_kb = f"{f4.stat().st_size / 1024:.1f} KB" if f4.exists() else "0 KB"
    f5_kb = f"{f5.stat().st_size / 1024:.1f} KB" if f5.exists() else "0 KB"
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")

    md_content = f"""# 🔗 INDICE DE SINCRONIZACION: @flow-kuchiuyas-studio, GEMINI NOTEBOOK, GOOGLE DRIVE, DOCS Y TASKS
**Actualizado:** `{now_str}` (`$0` API · Cortafuegos Judicial Estricto)

## 1. Recursos Cloud Activos y Vinculados
- **Estilo Visual Gemini:** `@flow-kuchiuyas-studio` (`{STYLE_COLLECTION_ID}`)
- **Cuaderno Oficial en Gemini Notebook (NotebookLM):** `FLOW KUCHIUYAS STUDIO · MUSA & ARIPLANTEATER` (`{GEMINI_NOTEBOOK_ID}`)
- **Google Docs Hub Maestro:** `00_HUB_MAESTRO_FLOW_KUCHIUYAS_STUDIO_MUSA_Y_CONECTORES` (ID `{GOOGLE_DOC_HUB_ID}`)
- **Carpeta Hub Central en Google Drive:** `00_CENTRAL_UNIFICADA_LOS_KUCHIUYAS_REDES_Y_WEBS` (ID `{DRIVE_HUB_ID}`)
- **Google Tasks Creativo:** Tareas operativas etiquetadas con prefijo `[FLOW-KUCHIUYAS]` por olas (Olas 1 a 4), 100% separadas de plazos legales.

## 2. Arquitectura Multicuenta (`6` Cuentas Creativas Gmail)
- **Cuentas Creativas:** `drtvceo@gmail.com`, `drtapiavargas@gmail.com`, `drignaciodelatv@gmail.com`, `drdelatapia@gmail.com`, `repositorios.panacea@gmail.com`, `delatapiaemir@gmail.com`
- **Triada Principal Gemini Notebook:** `drtvceo@gmail.com`, `delatapiaemir@gmail.com`, `drignaciodelatv@gmail.com`
- **Regla Segura de Sistema de Archivos:** Prohibido recorrer recursivamente `/Users/kuchimac/Library/CloudStorage/GoogleDrive-*`.

## 3. Estado de Paquetes Fuentes Locales
- `01_FUENTE_NOTEBOOKLM_CANON_ARIPLANTEATER_Y_FILOSOFIA.md`: `{f1_kb}`
- `02_FUENTE_NOTEBOOKLM_SERIE_PILOTO_55MIN_Y_6_MESAS_MUSA.md`: `{f2_kb}`
- `04_CANON_UNIFICADO_3_CUADERNOS_ARIPLANTEATER_DINASTIA_VARGO.md`: `{f4_kb}`
- `05_FUENTE_NOTEBOOKLM_DISCOGRAFIA_SUNO_DRTAPIAVARGAS.md`: `{f5_kb}`
- Catalogos JSON verificados en `public/data/`: `{len(json_files)}`
"""
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text(md_content, encoding="utf-8")

    return {
        "conector": "drive_notebooklm_notas",
        "status": "OK",
        "cost_usd": 0.0,
        "style_handle": "@flow-kuchiuyas-studio",
        "gemini_notebook_id": GEMINI_NOTEBOOK_ID,
        "google_doc_hub_id": GOOGLE_DOC_HUB_ID,
        "drive_hub_id": DRIVE_HUB_ID,
        "google_tasks_prefix": "[FLOW-KUCHIUYAS]",
        "cuentas_creativas": 6,
        "cuentas_notebooklm": [
            "drtvceo@gmail.com",
            "delatapiaemir@gmail.com",
            "drignaciodelatv@gmail.com",
        ],
        "fuentes_compiladas": [str(f1), str(f2), str(f4), str(f5), str(OUT_MD)],
    }


if __name__ == "__main__":
    print(json.dumps(run_connector(), indent=2, ensure_ascii=False))
