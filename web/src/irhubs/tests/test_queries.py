from django.test import Client, TestCase
from django.urls import reverse
from django.utils import translation

from irhubs.models import (
  ActionType,
  AlexaCommandBinding,
  IrCategory,
  IrCommand,
  LocalizedActionType,
  LocalizedIrCategory,
  LocalizedIrCommand,
  LocalizedRoom,
  LocalizedTargetDevice,
  Room,
  TargetDevice,
)


class IrhubsQueryTests(TestCase):
  def setUp(self):
    self.client = Client()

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

    LocalizedRoom.objects.create(room=self.room, language_code="ja", name="リビング")
    LocalizedRoom.objects.create(room=self.room, language_code="en", name="Living Room")
    LocalizedTargetDevice.objects.create(
      target_device=self.target,
      language_code="ja",
      name="照明",
    )
    LocalizedTargetDevice.objects.create(
      target_device=self.target,
      language_code="en",
      name="Light",
    )
    LocalizedActionType.objects.create(
      action_type=self.action,
      language_code="ja",
      name="つける",
    )
    LocalizedActionType.objects.create(
      action_type=self.action,
      language_code="en",
      name="Turn On",
    )
    LocalizedIrCategory.objects.create(
      category=self.category,
      language_code="ja",
      name="照明カテゴリ",
    )
    LocalizedIrCategory.objects.create(
      category=self.category,
      language_code="en",
      name="Lighting",
    )
    LocalizedIrCommand.objects.create(
      command=self.command,
      language_code="ja",
      name="電源ON",
    )
    LocalizedIrCommand.objects.create(
      command=self.command,
      language_code="en",
      name="Power On",
    )

    self.binding = AlexaCommandBinding.objects.create(
      room=self.room,
      target=self.target,
      action=self.action,
      command=self.command,
      priority=10,
      is_active=True,
    )

  def _get_command_list(self, lang: str):
    url = reverse("irhubs:command_list")
    base_lang = lang.split("-")[0].lower()

    candidate_url = url
    if url.startswith("/ja/") and base_lang != "ja":
      candidate_url = f"/{base_lang}{url[3:]}"

    self.client.cookies.clear()
    self.client.cookies["django_language"] = lang

    with translation.override(lang):
      response = self.client.get(candidate_url, HTTP_ACCEPT_LANGUAGE=lang)
      if response.status_code == 404 and candidate_url != url:
        response = self.client.get(url, HTTP_ACCEPT_LANGUAGE=lang)
      return response

  def test_command_list_resolves_japanese_labels(self):
    response = self._get_command_list("ja")
    self.assertEqual(response.status_code, 200)
    bindings = response.context["bindings"]
    self.assertEqual(len(bindings), 1)
    self.assertEqual(bindings[0].room_label, "リビング")
    self.assertEqual(bindings[0].target_label, "照明")
    self.assertEqual(bindings[0].action_label, "つける")
    self.assertEqual(bindings[0].command_label, "電源ON")

  def test_command_list_resolves_english_labels(self):
    response = self._get_command_list("en")
    self.assertEqual(response.status_code, 200)
    bindings = response.context["bindings"]
    self.assertEqual(len(bindings), 1)
    self.assertEqual(bindings[0].room_label, "Living Room")
    self.assertEqual(bindings[0].target_label, "Light")
    self.assertEqual(bindings[0].action_label, "Turn On")
    self.assertEqual(bindings[0].command_label, "Power On")

  def test_command_list_falls_back_when_locale_entry_is_missing(self):
    LocalizedRoom.objects.filter(room=self.room, language_code="fr").delete()
    response = self._get_command_list("fr")
    self.assertEqual(response.status_code, 200)
    bindings = response.context["bindings"]
    self.assertEqual(len(bindings), 1)
    self.assertTrue(bindings[0].room_label)

  def test_command_list_normalizes_regional_language_tag(self):
    response = self._get_command_list("en-US")
    self.assertEqual(response.status_code, 200)
    bindings = response.context["bindings"]
    self.assertEqual(bindings[0].room_label, "Living Room")

  def test_command_list_query_count_stays_bounded(self):
    with self.assertNumQueries(5):
      response = self._get_command_list("ja")
    self.assertEqual(response.status_code, 200)
