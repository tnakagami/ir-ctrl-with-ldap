from dataclasses import dataclass
import logging

from django.utils.translation import gettext

from irhubs.models import ActionType, AlexaCommandBinding, Room, TargetDevice
from irhubs.services.dispatch import dispatch_command

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class AlexaSpeechResult:
  text: str
  should_end_session: bool = True


def extract_slot_value(intent: dict, *slot_names: str) -> str | None:
  slots = intent.get("slots") or {}

  for slot_name in slot_names:
    slot = slots.get(slot_name) or {}
    if not slot:
      continue

    resolutions = (slot.get("resolutions") or {}).get("resolutionsPerAuthority") or []
    for authority in resolutions:
      if (authority.get("status") or {}).get("code") == "ER_SUCCESS_MATCH":
        values = authority.get("values") or []
        if values:
          matched = values[0].get("value") or {}
          if matched.get("id"):
            return matched["id"]
          if matched.get("name"):
            return matched["name"]

    raw_value = slot.get("value")
    if isinstance(raw_value, str) and raw_value.strip():
      return raw_value.strip()

  return None


def resolve_entity(model, token: str | None):
  if not token:
    return None

  base_qs = model.objects.filter(is_active=True)
  for lookup in ("code__iexact", "locals__name__iexact", "name__iexact"):
    entity = base_qs.filter(**{lookup: token}).first()
    if entity:
      return entity
  return None


def resolve_binding(room, target, action):
  base_qs = (
    AlexaCommandBinding.objects.select_related("command")
    .filter(
      is_active=True,
      command__alexa_enabled=True,
      target=target,
      action=action,
    )
    .order_by("priority", "id")
  )

  if room is not None:
    room_binding = base_qs.filter(room=room).first()
    if room_binding:
      return room_binding

  return base_qs.filter(room__isnull=True, allow_room_fallback=True).first()


def handle_alexa_payload(payload: dict) -> AlexaSpeechResult:
  request_obj = payload.get("request") or {}
  request_type = request_obj.get("type", "")

  if request_type == "LaunchRequest":
    return AlexaSpeechResult(gettext("IR hub is ready."), should_end_session=False)

  if request_type != "IntentRequest":
    return AlexaSpeechResult(gettext("Unsupported request."))

  intent = request_obj.get("intent") or {}
  intent_name = intent.get("name", "")

  if intent_name in ("AMAZON.StopIntent", "AMAZON.CancelIntent"):
    return AlexaSpeechResult(gettext("Cancelled."))

  room_token = extract_slot_value(intent, "Room")
  target_token = extract_slot_value(intent, "TargetCommand", "Target")
  action_token = extract_slot_value(intent, "ActionCommand", "Action")

  room = resolve_entity(Room, room_token) if room_token else None
  target = resolve_entity(TargetDevice, target_token)
  action = resolve_entity(ActionType, action_token)

  if room_token and room is None:
    return AlexaSpeechResult(gettext("Unknown room."))
  if target is None or action is None:
    return AlexaSpeechResult(gettext("Could not understand the device or action."))

  binding = resolve_binding(room, target, action)
  if binding is None:
    return AlexaSpeechResult(gettext("No matching IR command is configured."))

  outcome = dispatch_command(
    binding.command,
    source="alexa",
    actor=f"alexa:{intent_name}",
  )
  if outcome.ok:
    text = outcome.text if outcome.text is not None else gettext("Command sent.")
    return AlexaSpeechResult(text)

  logger.warning(
    "Alexa IR dispatch failed for binding=%s command=%s error=%s",
    binding.pk,
    binding.command_id,
    outcome.error,
  )
  return AlexaSpeechResult(gettext("Failed to send the IR command."))
