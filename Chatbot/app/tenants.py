import hmac
import json
import os
from pathlib import Path

BUSINESSES_DIR = Path("businesses")

def load_all():
    tenants = {}
    if not BUSINESSES_DIR.exists():
        return tenants
        
    for cfg_path in BUSINESSES_DIR.glob("*/config.json"):
        with open(cfg_path, "r", encoding="utf-8-sig") as f:
            cfg = json.load(f)
        cfg["_dir"] = cfg_path.parent
        cfg["_api_key"] = os.getenv(cfg["api_key_env"], "")
        tenants[cfg["id"]] = cfg
    return tenants

def get_tenant_by_key(api_key: str):
    for t in load_all().values():
        if t["_api_key"] and hmac.compare_digest(t["_api_key"], api_key):
            return t
    return None