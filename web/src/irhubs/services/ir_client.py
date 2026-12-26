import requests
from django.conf import settings
from irhubs.models import IrCommand


def send_ir_command(command: IrCommand, *, source: str, actor: str) -> dict:
  # Dispatch the command payload to the controller container over the backend network.
  base_url = settings.IR_CONTROLLER_URL.rstrip("/")
  endpoint = f"{base_url}/api/ir/send"
  timeout = getattr(settings, "IR_CONTROLLER_TIMEOUT", 5.0)
  payload = {
    "command_id": str(command.pk),
    "category": command.category.name,
    "name": command.name,
    "payload": command.payload,
    "repeat_count": command.repeat_count,
    "interval_ms": command.interval_ms,
    "source": source,
    "actor": actor,
  }

  try:
    response = requests.post(endpoint, json=payload, timeout=timeout)
    response.raise_for_status()
  except requests.RequestException as exc:
    return {"ok": False, "error": str(exc)}

  try:
    data = response.json()
  except ValueError:
    data = {"status_text": response.text}

  if isinstance(data, dict) and "ok" in data:
    return data
  return {"ok": True, "response": data}
