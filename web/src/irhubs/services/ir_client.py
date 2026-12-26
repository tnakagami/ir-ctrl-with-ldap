import requests
from dataclasses import dataclass
from django.conf import settings
from irhubs.models import IrCommand, ControllerEndpoint

@dataclass(frozen=True)
class ResolvedTarget:
  send_url: str
  timeout: float
  endpoint_code: str | None = None

def resolve_controller_target(
  endpoint: ControllerEndpoint | None = None,
  *,
  send_path: str = "/api/ir/send",
) -> ResolvedTarget:
  default_timeout = float(getattr(settings, "IR_CONTROLLER_TIMEOUT", 5.0))
  normalized_path = send_path if send_path.startswith("/") else f"/{send_path}"

  if endpoint is not None:
    if not endpoint.is_active:
      raise ValueError(f"ControllerEndpoint is inactive: {endpoint.code}")
    return ResolvedTarget(
      send_url=endpoint.build_send_url(normalized_path),
      timeout=float(endpoint.timeout_sec or default_timeout),
      endpoint_code=endpoint.code,
    )

  # DB に未指定時のフォールバック（既定 Endpoint → 環境変数）
  default_ep = ControllerEndpoint.objects.active().filter(is_default=True).first()
  if default_ep is not None:
    return ResolvedTarget(
      send_url=default_ep.build_send_url(normalized_path),
      timeout=float(default_ep.timeout_sec or default_timeout),
      endpoint_code=default_ep.code,
    )

  base_url = settings.IR_CONTROLLER_URL.rstrip("/")
  return ResolvedTarget(
    send_url=f"{base_url}{normalized_path}",
    timeout=default_timeout,
    endpoint_code=None,
  )


def send_ir_command(
  command: IrCommand,
  *,
  source: str,
  actor: str,
  endpoint: ControllerEndpoint | None = None,
) -> dict:
  try:
    target = resolve_controller_target(endpoint)
  except ValueError as exc:
    return {"ok": False, "error": str(exc)}
  # Dispatch the command payload to the controller container over the backend network.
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
    response = requests.post(target.send_url, json=payload, timeout=target.timeout)
    response.raise_for_status()
  except requests.RequestException as exc:
    return {"ok": False, "error": str(exc), "endpoint": target.endpoint_code}

  try:
    data = response.json()
  except ValueError:
    data = {"status_text": response.text}

  if isinstance(data, dict):
    data.setdefault("endpoint", target.endpoint_code)
    return data

  return {"ok": True, "data": data, "endpoint": target.endpoint_code}
