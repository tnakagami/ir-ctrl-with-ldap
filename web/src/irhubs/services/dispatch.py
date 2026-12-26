from dataclasses import dataclass
from irhubs.models import IrCommand, ControllerEndpoint
from irhubs.services.ir_client import send_ir_command
from irhubs.services.resolver import resolve_alexa_binding


@dataclass(frozen=True)
class DispatchOutcome:
  ok: bool
  command: IrCommand | None = None
  binding_id: str | None = None
  priority: int | None = None
  text: str | None = None
  error: str | None = None
  raw_result: dict | None = None


def dispatch_command(
  command: IrCommand,
  *,
  source: str,
  actor: str,
  endpoint: ControllerEndpoint | None = None,
):
  result = send_ir_command(command, source=source, actor=actor, endpoint=endpoint)

  if result.get("ok"):
    return DispatchOutcome(ok=True, command=command, raw_result=result)
  return DispatchOutcome(
    ok=False,
    command=command,
    error=result.get("error", "dispatch_failed"),
    raw_result=result,
  )


def dispatch_alexa_control(*, room_code: str, target_code: str, action_code: str) -> DispatchOutcome:
  binding = resolve_alexa_binding(
    room_code=room_code,
    target_code=target_code,
    action_code=action_code,
  )
  if not binding:
    return DispatchOutcome(ok=False, error="binding_not_found")

  result = send_ir_command(binding.command, source="alexa", actor="alexa", endpoint=binding.endpoint)

  if not result.get("ok"):
    return DispatchOutcome(
      ok=False,
      command=binding.command,
      binding_id=str(binding.pk),
      priority=binding.priority,
      error=result.get("error", "dispatch_failed"),
      raw_result=result,
    )

  return DispatchOutcome(
    ok=True,
    command=binding.command,
    binding_id=str(binding.pk),
    priority=binding.priority,
    text=result.get("data", {}).get("message"),
    raw_result=result,
  )
