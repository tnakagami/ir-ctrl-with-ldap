import json
import logging

from django.http import JsonResponse
from django.utils.translation import gettext
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from irhubs.models import ActionType, AlexaCommandBinding, Room, TargetDevice
from irhubs.services.dispatch import dispatch_command

logger = logging.getLogger(__name__)


def _alexa_speech_response(text, *, should_end_session=True):
  # Build a minimal Alexa Skills Kit JSON payload.
  return JsonResponse({
    "version": "1.0",
    "response": {
      "outputSpeech": {
        "type": "PlainText",
        "text": text,
      },
      "shouldEndSession": should_end_session,
    },
  })


def _extract_slot_value(intent, slot_name):
  # Support both standard slot values and entity resolution matches.
  slots = intent.get("slots") or {}
  slot = slots.get(slot_name) or {}

  resolutions = (slot.get("resolutions") or {}).get("resolutionsPerAuthority") or []
  for authority in resolutions:
    status_code = (authority.get("status") or {}).get("code")
    if status_code == "ER_SUCCESS_MATCH":
      values = authority.get("values") or []
      if values:
        matched = values[0].get("value") or {}
        if matched.get("id"):
          return matched["id"]
        if matched.get("name"):
          return matched["name"]

  raw_value = slot.get("value")
  return raw_value.strip() if isinstance(raw_value, str) else None


def _resolve_entity(model, token):
  # Match an active entity by code, localized name, or base name.
  if not token:
    return None

  base_qs = model.objects.filter(is_active=True)

  entity = base_qs.filter(code__iexact=token).first()
  if entity:
    return entity

  entity = base_qs.filter(locals__name__iexact=token).first()
  if entity:
    return entity

  return base_qs.filter(name__iexact=token).first()


def _resolve_binding(room, target, action):
  # Prefer an exact room match first, then fall back to shared bindings.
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


@csrf_exempt
@require_POST
def control_home_webhook(request):
  # Parse incoming JSON from Nginx proxy_pass at /api/alexa/skill/ir/.
  try:
    payload = json.loads(request.body.decode("utf-8"))
  except (UnicodeDecodeError, json.JSONDecodeError):
    return JsonResponse({"error": "invalid json"}, status=400)

  request_obj = payload.get("request") or {}
  request_type = request_obj.get("type", "")

  if request_type == "LaunchRequest":
    return _alexa_speech_response(gettext("IR hub is ready."), should_end_session=False)

  if request_type != "IntentRequest":
    return _alexa_speech_response(gettext("Unsupported request."))

  intent = request_obj.get("intent") or {}
  intent_name = intent.get("name", "")

  if intent_name in ("AMAZON.StopIntent", "AMAZON.CancelIntent"):
    return _alexa_speech_response(gettext("Cancelled."))

  room_token = _extract_slot_value(intent, "Room")
  target_token = _extract_slot_value(intent, "Target")
  action_token = _extract_slot_value(intent, "Action")

  room = _resolve_entity(Room, room_token) if room_token else None
  target = _resolve_entity(TargetDevice, target_token)
  action = _resolve_entity(ActionType, action_token)

  if room_token and room is None:
    return _alexa_speech_response(gettext("Unknown room."))
  if target is None or action is None:
    return _alexa_speech_response(gettext("Could not understand the device or action."))

  binding = _resolve_binding(room, target, action)

  if binding is None:
    return _alexa_speech_response(gettext("No matching IR command is configured."))

  outcome = dispatch_command(
    binding.command,
    source="alexa",
    actor=f"alexa:{intent_name}",
  )

  if outcome.ok:
    text = outcome.text if outcome.text is not None else gettext("Command sent.")

    return _alexa_speech_response(text)

  logger.warning(
    "Alexa IR dispatch failed for binding=%s command=%s error=%s",
    binding.pk,
    binding.command_id,
    outcome.error,
  )

  return _alexa_speech_response(gettext("Failed to send the IR command."))
