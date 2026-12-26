import json
from types import SimpleNamespace
from unittest.mock import patch

from django.test import Client, TestCase
from django.urls import reverse

from irhubs.models import (
  ActionType,
  AlexaCommandBinding,
  IrCategory,
  IrCommand,
  Room,
  TargetDevice,
)


class IrhubsAlexaTests(TestCase):
  def setUp(self):
    self.client = Client()
    self.url = reverse("alexa_skill_ir")

    self.category = IrCategory.objects.create(name="照明", priority=10)
    self.command = IrCommand.objects.create(
      category=self.category,
      name="light_on",
      payload="IR_ON",
      priority=10,
      alexa_enabled=True,
    )
    self.room = Room.objects.create(
      code="living",
      name="living",
      priority=10,
      is_active=True,
    )
    self.target = TargetDevice.objects.create(
      code="light",
      name="light",
      priority=10,
      is_active=True,
    )
    self.action = ActionType.objects.create(
      code="on",
      name="on",
      priority=10,
      is_active=True,
    )
    self.binding = AlexaCommandBinding.objects.create(
      room=self.room,
      target=self.target,
      action=self.action,
      command=self.command,
      is_active=True,
    )

  def _post_alexa(self, payload):
    return self.client.post(
      self.url,
      data=json.dumps(payload),
      content_type="application/json",
    )

  def test_launch_request_returns_speech_response(self):
    # LaunchRequest should return a valid Alexa response without dispatching IR.
    payload = {
      "version": "1.0",
      "request": {"type": "LaunchRequest"},
    }

    with patch("irhubs.views.alexa.dispatch_command") as mock_dispatch:
      response = self._post_alexa(payload)

    self.assertEqual(response.status_code, 200)
    body = response.json()
    self.assertIn("response", body)
    self.assertIn("outputSpeech", body["response"])
    mock_dispatch.assert_not_called()

  def test_intent_request_dispatches_bound_command(self):
    # Matching Room, Target, and Action slots should dispatch the bound command.
    payload = {
      "version": "1.0",
      "request": {
        "type": "IntentRequest",
        "intent": {
          "name": "ControlDeviceIntent",
          "slots": {
            "Room": {"name": "Room", "value": "living"},
            "Target": {"name": "Target", "value": "light"},
            "Action": {"name": "Action", "value": "on"},
          },
        },
      },
    }

    outcome = SimpleNamespace(ok=True, error="")
    with patch(
      "irhubs.views.alexa.dispatch_command",
      return_value=outcome,
    ) as mock_dispatch:
      response = self._post_alexa(payload)

    self.assertEqual(response.status_code, 200)
    mock_dispatch.assert_called_once_with(
      self.command,
      source="alexa",
      actor="alexa:ControlDeviceIntent",
    )

  def test_intent_request_falls_back_to_unbound_room_binding(self):
    # Shared room=None bindings require allow_room_fallback=True to match.
    AlexaCommandBinding.objects.create(
      room=None,
      target=self.target,
      action=self.action,
      command=self.command,
      is_active=True,
      allow_room_fallback=True,
    )
    payload = {
      "version": "1.0",
      "request": {
        "type": "IntentRequest",
        "intent": {
          "name": "ControlDeviceIntent",
          "slots": {
            "Target": {"name": "Target", "value": "light"},
            "Action": {"name": "Action", "value": "on"},
          },
        },
      },
    }

    outcome = SimpleNamespace(ok=True, error="")
    with patch(
      "irhubs.views.alexa.dispatch_command",
      return_value=outcome,
    ) as mock_dispatch:
      response = self._post_alexa(payload)

    self.assertEqual(response.status_code, 200)
    mock_dispatch.assert_called_once_with(
      self.command,
      source="alexa",
      actor="alexa:ControlDeviceIntent",
    )

  def test_intent_request_handles_unmatched_binding_gracefully(self):
    # Unmatched slots should return 200 with guidance and skip dispatch.
    payload = {
      "version": "1.0",
      "request": {
        "type": "IntentRequest",
        "intent": {
          "name": "ControlDeviceIntent",
          "slots": {
            "Room": {"name": "Room", "value": "living"},
            "Target": {"name": "Target", "value": "tv"},
            "Action": {"name": "Action", "value": "off"},
          },
        },
      },
    }

    with patch("irhubs.views.alexa.dispatch_command") as mock_dispatch:
      response = self._post_alexa(payload)

    self.assertEqual(response.status_code, 200)
    mock_dispatch.assert_not_called()

  def test_intent_request_skips_fallback_when_allow_room_fallback_is_false(self):
    # Shared room=None bindings must not match when allow_room_fallback is False.
    AlexaCommandBinding.objects.create(
      room=None,
      target=self.target,
      action=self.action,
      command=self.command,
      is_active=True,
      allow_room_fallback=False,
    )
    payload = {
      "version": "1.0",
      "request": {
        "type": "IntentRequest",
        "intent": {
          "name": "ControlDeviceIntent",
          "slots": {
            "Target": {"name": "Target", "value": "light"},
            "Action": {"name": "Action", "value": "on"},
          },
        },
      },
    }

    with patch("irhubs.views.alexa.dispatch_command") as mock_dispatch:
      response = self._post_alexa(payload)

    self.assertEqual(response.status_code, 200)
    mock_dispatch.assert_not_called()

  def test_intent_request_returns_unknown_room_without_fallback(self):
    # Unknown room slots should reject early rather than falling back to room=None.
    AlexaCommandBinding.objects.create(
      room=None,
      target=self.target,
      action=self.action,
      command=self.command,
      is_active=True,
      allow_room_fallback=True,
    )
    payload = {
      "version": "1.0",
      "request": {
        "type": "IntentRequest",
        "intent": {
          "name": "ControlDeviceIntent",
          "slots": {
            "Room": {"name": "Room", "value": "bedroom"},
            "Target": {"name": "Target", "value": "light"},
            "Action": {"name": "Action", "value": "on"},
          },
        },
      },
    }

    with patch("irhubs.views.alexa.dispatch_command") as mock_dispatch:
      response = self._post_alexa(payload)

    self.assertEqual(response.status_code, 200)
    mock_dispatch.assert_not_called()
    speech = response.json()["response"]["outputSpeech"]["text"]
    self.assertIn("Unknown room", speech)

  def test_intent_request_handles_dispatch_failure_gracefully(self):
    # Failed dispatch outcomes should return 200 with a failure speech message.
    payload = {
      "version": "1.0",
      "request": {
        "type": "IntentRequest",
        "intent": {
          "name": "ControlDeviceIntent",
          "slots": {
            "Room": {"name": "Room", "value": "living"},
            "Target": {"name": "Target", "value": "light"},
            "Action": {"name": "Action", "value": "on"},
          },
        },
      },
    }

    outcome = SimpleNamespace(ok=False, error="ir_send_failed")
    with patch(
      "irhubs.views.alexa.dispatch_command",
      return_value=outcome,
    ) as mock_dispatch:
      response = self._post_alexa(payload)

    self.assertEqual(response.status_code, 200)
    mock_dispatch.assert_called_once_with(
      self.command,
      source="alexa",
      actor="alexa:ControlDeviceIntent",
    )
    speech = response.json()["response"]["outputSpeech"]["text"]
    self.assertIn("Failed to send", speech)

  def test_intent_request_resolves_entity_by_resolution_id_first(self):
    # Prefer resolved authority id over both raw slot value and resolved name.
    payload = {
      "version": "1.0",
      "request": {
        "type": "IntentRequest",
        "intent": {
          "name": "ControlDeviceIntent",
          "slots": {
            "Room": {
              "name": "Room",
              "value": "spoken_living_alias",
              "resolutions": {
                "resolutionsPerAuthority": [
                  {
                    "status": {"code": "ER_SUCCESS_MATCH"},
                    "values": [
                      {"value": {"id": "living", "name": "Ignored Name"}}
                    ],
                  }
                ]
              },
            },
            "Target": {
              "name": "Target",
              "value": "spoken_light_alias",
              "resolutions": {
                "resolutionsPerAuthority": [
                  {
                    "status": {"code": "ER_SUCCESS_MATCH"},
                    "values": [
                      {"value": {"id": "light", "name": "Ignored Target"}}
                    ],
                  }
                ]
              },
            },
            "Action": {
              "name": "Action",
              "value": "spoken_on_alias",
              "resolutions": {
                "resolutionsPerAuthority": [
                  {
                    "status": {"code": "ER_SUCCESS_MATCH"},
                    "values": [
                      {"value": {"id": "on", "name": "Ignored Action"}}
                    ],
                  }
                ]
              },
            },
          },
        },
      },
    }

    outcome = SimpleNamespace(ok=True, error="")
    with patch(
      "irhubs.views.alexa.dispatch_command",
      return_value=outcome,
    ) as mock_dispatch:
      response = self._post_alexa(payload)

    self.assertEqual(response.status_code, 200)
    mock_dispatch.assert_called_once_with(
      self.command,
      source="alexa",
      actor="alexa:ControlDeviceIntent",
    )

  def test_intent_request_resolves_entity_by_resolution_name_when_id_missing(self):
    # Fall back to resolved authority name when id is absent.
    payload = {
      "version": "1.0",
      "request": {
        "type": "IntentRequest",
        "intent": {
          "name": "ControlDeviceIntent",
          "slots": {
            "Room": {
              "name": "Room",
              "value": "unknown_raw",
              "resolutions": {
                "resolutionsPerAuthority": [
                  {
                    "status": {"code": "ER_SUCCESS_MATCH"},
                    "values": [{"value": {"name": "living"}}],
                  }
                ]
              },
            },
            "Target": {"name": "Target", "value": "light"},
            "Action": {"name": "Action", "value": "on"},
          },
        },
      },
    }

    outcome = SimpleNamespace(ok=True, error="")
    with patch(
      "irhubs.views.alexa.dispatch_command",
      return_value=outcome,
    ) as mock_dispatch:
      response = self._post_alexa(payload)

    self.assertEqual(response.status_code, 200)
    mock_dispatch.assert_called_once_with(
      self.command,
      source="alexa",
      actor="alexa:ControlDeviceIntent",
    )

  def test_intent_request_falls_back_to_raw_value_on_resolution_miss(self):
    # Non-matching authorities should fall back to raw slot value.
    payload = {
      "version": "1.0",
      "request": {
        "type": "IntentRequest",
        "intent": {
          "name": "ControlDeviceIntent",
          "slots": {
            "Room": {
              "name": "Room",
              "value": "living",
              "resolutions": {
                "resolutionsPerAuthority": [
                  {"status": {"code": "ER_SUCCESS_NO_MATCH"}}
                ]
              },
            },
            "Target": {"name": "Target", "value": "light"},
            "Action": {"name": "Action", "value": "on"},
          },
        },
      },
    }

    outcome = SimpleNamespace(ok=True, error="")
    with patch(
      "irhubs.views.alexa.dispatch_command",
      return_value=outcome,
    ) as mock_dispatch:
      response = self._post_alexa(payload)

    self.assertEqual(response.status_code, 200)
    mock_dispatch.assert_called_once_with(
      self.command,
      source="alexa",
      actor="alexa:ControlDeviceIntent",
    )

  def test_invalid_json_returns_response_without_dispatching(self):
    # Malformed JSON bodies should not crash or dispatch any IR command.
    with patch("irhubs.views.alexa.dispatch_command") as mock_dispatch:
      response = self.client.post(
        self.url,
        data="{invalid-json",
        content_type="application/json",
      )

    self.assertIn(response.status_code, (400, 200))
    mock_dispatch.assert_not_called()

  def test_stop_and_cancel_intents_return_speech_without_dispatching(self):
    # Stop and Cancel intents should reply cleanly and skip IR dispatch.
    for intent_name in ("AMAZON.StopIntent", "AMAZON.CancelIntent"):
      with self.subTest(intent_name=intent_name):
        payload = {
          "version": "1.0",
          "request": {
            "type": "IntentRequest",
            "intent": {"name": intent_name, "slots": {}},
          },
        }

        with patch("irhubs.views.alexa.dispatch_command") as mock_dispatch:
          response = self._post_alexa(payload)

        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertIn("outputSpeech", body["response"])
        mock_dispatch.assert_not_called()

  def test_unsupported_request_type_returns_speech_without_dispatching(self):
    # Unsupported Alexa request types should still return a valid speech payload.
    payload = {
      "version": "1.0",
      "request": {"type": "SessionEndedRequest"},
    }

    with patch("irhubs.views.alexa.dispatch_command") as mock_dispatch:
      response = self._post_alexa(payload)

    self.assertEqual(response.status_code, 200)
    body = response.json()
    self.assertIn("outputSpeech", body["response"])
    mock_dispatch.assert_not_called()
