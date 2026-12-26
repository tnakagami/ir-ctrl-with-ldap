import uuid
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.db.models.deletion import ProtectedError
from django.test import Client, TestCase
from django.urls import reverse

from irhubs.models import (
  ActionType,
  AlexaCommandBinding,
  IrCategory,
  IrCommand,
  LocalizedRoom,
  Room,
  TargetDevice,
)
from irhubs.services.dispatch import DispatchOutcome


class IrhubsViewsTests(TestCase):
  def setUp(self):
    self.client = Client()
    user_model = get_user_model()
    self.user = user_model.objects.create_user(
      username="operator",
      password="test-password-123",
    )
    self.client.force_login(self.user)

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
    self.category = IrCategory.objects.create(
      name="照明",
      priority=10,
    )
    self.command = IrCommand.objects.create(
      category=self.category,
      name="照明ON",
      payload="IR_ON",
      priority=10,
    )
    self.binding = AlexaCommandBinding.objects.create(
      room=self.room,
      target=self.target,
      action=self.action,
      command=self.command,
    )

  @patch("irhubs.views.web.dispatch_command")
  def test_command_send_success_redirects_with_message(self, mock_dispatch):
    # Dispatching a valid command should flash a success message and redirect.
    mock_dispatch.return_value = DispatchOutcome(ok=True, error=None)
    url = reverse("irhubs:command_send", kwargs={"pk": self.command.pk})

    response = self.client.post(url, follow=True)

    self.assertRedirects(response, reverse("irhubs:command_list"))
    mock_dispatch.assert_called_once_with(
      self.command,
      source="web",
      actor=self.user.get_username(),
    )
    messages = [str(m) for m in response.context["messages"]]
    self.assertTrue(any("Sent:" in m or "送信" in m for m in messages))

  @patch("irhubs.views.web.dispatch_command")
  def test_command_send_failure_redirects_with_error_message(self, mock_dispatch):
    # Failed controller dispatch should surface an error message without 500.
    mock_dispatch.return_value = DispatchOutcome(ok=False, error="timeout")
    url = reverse("irhubs:command_send", kwargs={"pk": self.command.pk})

    response = self.client.post(url, follow=True)

    self.assertRedirects(response, reverse("irhubs:command_list"))
    messages = [str(m) for m in response.context["messages"]]
    self.assertTrue(any("timeout" in m for m in messages))

  def test_command_send_missing_uuid_returns_404(self):
    # Unknown command UUIDs must return 404.
    url = reverse("irhubs:command_send", kwargs={"pk": uuid.uuid4()})
    response = self.client.post(url)
    self.assertEqual(response.status_code, 404)

  def test_delete_protected_error_redirects_with_message(self):
    # ProtectedError on delete should be caught and redirected back to the list.
    url = reverse("irhubs:room_delete", kwargs={"pk": self.room.pk})
    with patch.object(
      Room,
      "delete",
      side_effect=ProtectedError("protected", {self.binding}),
    ):
      response = self.client.post(url, follow=True)

    self.assertRedirects(response, reverse("irhubs:room_list"))
    messages = [str(m) for m in response.context["messages"]]
    self.assertTrue(
      any(
        "other records" in m.lower()
        or "referenced" in m.lower()
        or "削除" in m
        or "保護" in m
        for m in messages
      )
    )

  def test_room_create_rolls_back_when_formset_is_invalid(self):
    # Verify whether RoomLocalizedFormSet validation is actually enforced.
    url = reverse("irhubs:room_localized_create")
    payload = {
      "code": "study",
      "name": "study",
      "priority": 10,
      "is_active": "on",
      "localizedroom_set-TOTAL_FORMS": "2",
      "localizedroom_set-INITIAL_FORMS": "0",
      "localizedroom_set-MIN_NUM_FORMS": "0",
      "localizedroom_set-MAX_NUM_FORMS": "1000",
      "localizedroom_set-0-language_code": "ja",
      "localizedroom_set-0-name": "スタディ",
      "localizedroom_set-1-language_code": "ja",
      "localizedroom_set-1-name": "スタディ重複",
    }

    response = self.client.post(url, data=payload)

    self.assertEqual(
      response.status_code,
      200,
      msg=f"Unexpected redirect to {response.get('Location')}",
    )
    self.assertFalse(Room.objects.filter(code="study").exists())
    self.assertEqual(LocalizedRoom.objects.count(), 0)

  def test_room_update_rolls_back_when_formset_is_invalid(self):
    localized, _ = LocalizedRoom.objects.update_or_create(
      room=self.room,
      language_code="ja",
      defaults={"name": "リビング"},
    )
    url = reverse("irhubs:room_localized_edit", kwargs={"pk": self.room.pk})
    payload = {
      "code": "living",
      "name": "living-updated",
      "priority": 99,
      "is_active": "on",
      "locals-TOTAL_FORMS": "1",
      "locals-INITIAL_FORMS": "1",
      "locals-MIN_NUM_FORMS": "0",
      "locals-MAX_NUM_FORMS": "1000",
      "locals-0-id": str(localized.pk),
      "locals-0-room": str(self.room.pk),
      "locals-0-language_code": "ja",
      "locals-0-name": "リビング更新",
    }

    with patch(
      "irhubs.views.web.RoomLocalizedFormSet.is_valid",
      return_value=False,
    ):
      response = self.client.post(url, data=payload)

    self.assertEqual(response.status_code, 200)
    self.room.refresh_from_db()
    localized.refresh_from_db()
    self.assertEqual(self.room.name, "living")
    self.assertEqual(self.room.priority, 10)
    self.assertEqual(localized.name, "リビング")
