from irhubs.models import AlexaCommandBinding


def _extract_resolution_value(slot: dict) -> str:
  # Prefer ER_SUCCESS_MATCH canonical value; fall back to raw slot value.
  resolutions = slot.get("resolutions", {}).get("resolutionsPerAuthority", [])
  for entry in resolutions:
    status_code = entry.get("status", {}).get("code")
    if status_code == "ER_SUCCESS_MATCH":
      values = entry.get("values", [])
      if values:
        value = values[0].get("value", {})
        if value.get("name"):
          return str(value["name"]).strip().lower()
        if value.get("id"):
          return str(value["id"]).strip().lower()
  return str(slot.get("value", "")).strip().lower()


def extract_alexa_slots(payload: dict) -> dict:
  slots = payload.get("request", {}).get("intent", {}).get("slots", {})
  return {
    "room": _extract_resolution_value(slots.get("room", {})),
    "target_value": _extract_resolution_value(slots.get("target", {})),
    "action_key": _extract_resolution_value(slots.get("action", {})),
  }


def resolve_alexa_binding(*, room_code: str, target_code: str, action_code: str):
  # Match room-specific binding first; fall back to default room binding only when allowed.
  base_qs = (
    AlexaCommandBinding.objects.select_related("room", "target", "action", "command", "endpoint")
    .filter(
      target__code=target_code,
      target__is_active=True,
      action__code=action_code,
      action__is_active=True,
      is_active=True,
      command__alexa_enabled=True,
    )
  )

  if room_code:
    binding = (
      base_qs.filter(room__code=room_code, room__is_active=True)
      .order_by("priority", "updated_at")
      .first()
    )
    if binding:
      return binding
    return (
      base_qs.filter(room__isnull=True, allow_room_fallback=True)
      .order_by("priority", "updated_at")
      .first()
    )

  return base_qs.filter(room__isnull=True).order_by("priority", "updated_at").first()
