import csv
import hashlib
import hmac
import json
import os
import threading
from datetime import datetime

import httpx

_lock = threading.Lock()


def save_booking(tenant, data):
    """Validate and append a booking. Returns the saved row, or None."""
    fields = tenant["booking"]["fields"]
    row = {k: str(data.get(k, "")).strip() for k in fields}

    if not all(row.values()):
        return None
    if "phone" in row and sum(c.isdigit() for c in row["phone"]) < 8:
        return None

    path = tenant["_dir"] / "appointments.csv"
    with _lock:
        new_file = not path.exists() or path.stat().st_size == 0
        with open(path, "a", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            if new_file:
                w.writerow(["received_at"] + fields)
            w.writerow([datetime.now().strftime("%Y-%m-%d %H:%M")] + [row[k] for k in fields])
    return row


def send_webhook(tenant, event, payload):
    """POST a signed event to the business's own system (CRM, Zapier, n8n...)."""
    url = tenant["booking"].get("webhook_url")
    if not url:
        return
    body = json.dumps(
        {"event": event, "business": tenant["id"], "data": payload}, ensure_ascii=False
    ).encode("utf-8")
    secret = os.getenv(tenant["booking"].get("webhook_secret_env", ""), "")
    signature = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    try:
        httpx.post(
            url,
            content=body,
            headers={"Content-Type": "application/json", "X-Signature": signature},
            timeout=10,
        )
    except Exception as e:
        print(f"Webhook failed for {tenant['id']}: {e}")