import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from irhubs.services.alexa_auth import AlexaAuthError, authenticate_alexa_request
from irhubs.services.alexa_skill import AlexaSpeechResult, handle_alexa_payload


def _alexa_speech_response(result: AlexaSpeechResult) -> JsonResponse:
  return JsonResponse({
    "version": "1.0",
    "response": {
      "outputSpeech": {
        "type": "PlainText",
        "text": result.text,
      },
      "shouldEndSession": result.should_end_session,
    },
  })


@csrf_exempt
@require_POST
def control_home_webhook(request):
  raw_body = request.body
  try:
    payload = json.loads(raw_body.decode("utf-8"))
  except (UnicodeDecodeError, json.JSONDecodeError):
    return JsonResponse({"error": "invalid json"}, status=400)

  try:
    authenticate_alexa_request(request, payload, raw_body=raw_body)
  except AlexaAuthError as exc:
    return JsonResponse({"error": str(exc)}, status=exc.status_code)

  result = handle_alexa_payload(payload)
  return _alexa_speech_response(result)
