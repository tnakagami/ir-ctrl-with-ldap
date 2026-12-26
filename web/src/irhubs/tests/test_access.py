import uuid

from django.contrib.auth import get_user_model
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


class IrhubsAccessTests(TestCase):
  def setUp(self):
    self.client = Client()
    user_model = get_user_model()
    self.user = user_model.objects.create_user(
      username="operator",
      password="test-password-123",
    )

    self.room = Room.objects.create(code="living", name="living")
    self.target = TargetDevice.objects.create(code="light", name="light")
    self.action = ActionType.objects.create(code="on", name="on")
    self.category = IrCategory.objects.create(name="照明")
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

  def test_command_list_allows_anonymous_read_only(self):
    # Anonymous users can view the command list without logging in.
    response = self.client.get(reverse("irhubs:command_list"))
    self.assertEqual(response.status_code, 200)
    self.assertIn("bindings", response.context)

  def test_anonymous_mutations_return_403(self):
    # Anonymous requests to send, create, edit, or delete routes must return 403.
    missing_pk = uuid.uuid4()
    post_urls = [
      reverse("irhubs:command_send", kwargs={"pk": self.command.pk}),
      reverse("irhubs:alexa_binding_create"),
      reverse("irhubs:alexa_binding_update", kwargs={"pk": self.binding.pk}),
      reverse("irhubs:room_create"),
      reverse("irhubs:room_update", kwargs={"pk": self.room.pk}),
      reverse("irhubs:target_device_create"),
      reverse("irhubs:target_device_update", kwargs={"pk": self.target.pk}),
      reverse("irhubs:action_create"),
      reverse("irhubs:action_update", kwargs={"pk": self.action.pk}),
      reverse("irhubs:category_create"),
      reverse("irhubs:category_update", kwargs={"pk": self.category.pk}),
      reverse("irhubs:command_master_create"),
      reverse("irhubs:command_master_update", kwargs={"pk": self.command.pk}),
      reverse("irhubs:room_delete", kwargs={"pk": missing_pk}),
      reverse("irhubs:target_device_delete", kwargs={"pk": self.target.pk}),
      reverse("irhubs:action_delete", kwargs={"pk": self.action.pk}),
      reverse("irhubs:category_delete", kwargs={"pk": self.category.pk}),
      reverse("irhubs:command_master_delete", kwargs={"pk": self.command.pk}),
      reverse("irhubs:alexa_binding_delete", kwargs={"pk": self.binding.pk}),
    ]
    for url in post_urls:
      with self.subTest(url=url):
        response = self.client.post(url)
        self.assertEqual(response.status_code, 403)

    get_urls = [
      reverse("irhubs:alexa_binding_create"),
      reverse("irhubs:alexa_binding_update", kwargs={"pk": self.binding.pk}),
      reverse("irhubs:room_create"),
      reverse("irhubs:room_update", kwargs={"pk": self.room.pk}),
      reverse("irhubs:target_device_create"),
      reverse("irhubs:target_device_update", kwargs={"pk": self.target.pk}),
      reverse("irhubs:action_create"),
      reverse("irhubs:action_update", kwargs={"pk": self.action.pk}),
      reverse("irhubs:category_create"),
      reverse("irhubs:category_update", kwargs={"pk": self.category.pk}),
      reverse("irhubs:command_master_create"),
      reverse("irhubs:command_master_update", kwargs={"pk": self.command.pk}),
    ]
    for url in get_urls:
      with self.subTest(url=url):
        response = self.client.get(url)
        self.assertEqual(response.status_code, 403)

  def test_delete_endpoints_reject_get_with_403(self):
    # Authenticated GET requests to POST-only delete routes must return 403.
    self.client.force_login(self.user)
    delete_urls = [
      reverse("irhubs:room_delete", kwargs={"pk": self.room.pk}),
      reverse("irhubs:target_device_delete", kwargs={"pk": self.target.pk}),
      reverse("irhubs:action_delete", kwargs={"pk": self.action.pk}),
      reverse("irhubs:category_delete", kwargs={"pk": self.category.pk}),
      reverse("irhubs:command_master_delete", kwargs={"pk": self.command.pk}),
      reverse("irhubs:alexa_binding_delete", kwargs={"pk": self.binding.pk}),
    ]
    for url in delete_urls:
      with self.subTest(url=url):
        response = self.client.get(url)
        self.assertEqual(response.status_code, 403)

  def test_command_send_rejects_get_with_405(self):
    # Authenticated GET requests to command_send must return 405.
    self.client.force_login(self.user)
    url = reverse("irhubs:command_send", kwargs={"pk": self.command.pk})
    response = self.client.get(url)
    self.assertEqual(response.status_code, 405)
