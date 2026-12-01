#!/usr/bin/env python3
"""Switch Buhardilla workflow to infrared_ac (Aire Buhardilla Brokton) via n8n PUT."""

from __future__ import annotations

import json
import os
import sys
import urllib.request
from pathlib import Path

WORKFLOW_ID = "HPaa9jGQmpDex41t"
ROOT = Path(__file__).resolve().parent

CONFIG_JS = """return [{json:{
  room:"Buhardilla",
  sensor_id:"bf308f2ce979bf28efhzfv",
  radiator_id:"bf4e5839a6d996b75fpia8",
  ir_hub_id:"bfd7e85ebbdfc85211ejhf",
  temperature_code:"temp_current",
  scale:1,
  min_c:22,
  target_c:22,
  target_mode:"heat",
  target_fan:"auto",
  auto_off_minutes:45,
  auto_off_above_c:22,
  max_age_minutes:30,
  dry_run:false,
  manual_commands:true,
  force_ac_test:false
}}];"""


def main() -> int:
    base = os.environ.get("N8N_BASE_URL", "").rstrip("/")
    key = os.environ.get("N8N_API_KEY", "")
    if not base or not key:
        print("N8N_BASE_URL and N8N_API_KEY required", file=sys.stderr)
        return 1

    decidir = (ROOT / "n8n_buhardilla_ac_decidir.js").read_text(encoding="utf-8").strip()
    validar = (ROOT / "n8n_mateo_ac_validar.js").read_text(encoding="utf-8").strip()
    ultima = (ROOT / "n8n_buhardilla_ac_ultima_comprobacion.js").read_text(encoding="utf-8").strip()

    headers = {"X-N8N-API-KEY": key}

    wf = json.loads(
        urllib.request.urlopen(
            urllib.request.Request(f"{base}/api/v1/workflows/{WORKFLOW_ID}", headers=headers)
        ).read()
    )

    for node in wf.get("nodes") or []:
        name = node.get("name")
        if name == "Configuracion":
            node.setdefault("parameters", {})["jsCode"] = CONFIG_JS
        elif name == "Decidir temperatura":
            node.setdefault("parameters", {})["jsCode"] = decidir
        elif name == "Validar resultado":
            node.setdefault("parameters", {})["jsCode"] = validar
        elif name == "Ultima comprobacion":
            node.setdefault("parameters", {})["jsCode"] = ultima

    settings = wf.get("settings") or {}
    allowed_settings = {
        k: settings[k]
        for k in (
            "executionOrder",
            "timezone",
            "callerPolicy",
            "saveDataErrorExecution",
            "saveDataSuccessExecution",
            "saveManualExecutions",
            "errorWorkflow",
            "executionTimeout",
        )
        if k in settings
    }
    allowed_settings["saveManualExecutions"] = True

    body = {
        "name": wf["name"],
        "nodes": wf["nodes"],
        "connections": wf["connections"],
        "settings": allowed_settings,
    }

    req = urllib.request.Request(
        f"{base}/api/v1/workflows/{WORKFLOW_ID}",
        data=json.dumps(body).encode("utf-8"),
        method="PUT",
        headers={"X-N8N-API-KEY": key, "Content-Type": "application/json"},
    )
    updated = json.loads(urllib.request.urlopen(req).read())
    print(
        json.dumps(
            {
                "ok": True,
                "id": updated.get("id"),
                "name": updated.get("name"),
                "updatedAt": updated.get("updatedAt"),
                "radiator_id": "bf4e5839a6d996b75fpia8",
                "ir_hub_id": "bfd7e85ebbdfc85211ejhf",
            },
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())