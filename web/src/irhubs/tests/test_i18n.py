from types import SimpleNamespace
from unittest.mock import patch

from django.test import SimpleTestCase, TestCase, override_settings

from irhubs.models import IrCategory, IrCommand, LocalizedIrCommand, Room, LocalizedRoom
from irhubs.utils.i18n import resolve_localized_name


class ResolveLocalizedNameUnitTests(SimpleTestCase):
  def test_prefers_exact_and_regional_language_codes(self):
    # Match exact language_code first, then normalize regional tags like ja-JP.
    obj = SimpleNamespace(
      name="master_name",
      locals=SimpleNamespace(
        all=lambda: [
          SimpleNamespace(language_code="en", name="Master English"),
          SimpleNamespace(language_code="ja", name="マスター日本語"),
        ]
      ),
    )

    self.assertEqual(resolve_localized_name(obj, lang="en"), "Master English")
    self.assertEqual(resolve_localized_name(obj, lang="ja-JP"), "マスター日本語")

  def test_falls_back_to_ja_then_en_then_master_field(self):
    # Missing requested locale should fall back through ja, en, and fallback_field.
    obj_with_ja = SimpleNamespace(
      name="fallback_name",
      locals=SimpleNamespace(
        all=lambda: [
          SimpleNamespace(language_code="en", name="English Name"),
          SimpleNamespace(language_code="ja", name="日本語名"),
        ]
      ),
    )
    self.assertEqual(resolve_localized_name(obj_with_ja, lang="fr"), "日本語名")

    obj_with_en_only = SimpleNamespace(
      name="fallback_name",
      locals=SimpleNamespace(
        all=lambda: [
          SimpleNamespace(language_code="en", name="English Name"),
        ]
      ),
    )
    self.assertEqual(resolve_localized_name(obj_with_en_only, lang="fr"), "English Name")

    obj_without_locals = SimpleNamespace(name="fallback_name")
    self.assertEqual(resolve_localized_name(obj_without_locals, lang="fr"), "fallback_name")

  def test_uses_prefetched_cache_without_calling_manager_all(self):
    # When _prefetched_objects_cache contains locals, manager.all() must not run.
    def fail_if_called():
      raise AssertionError("manager.all() should not be called when prefetched")

    cached_rows = [
      SimpleNamespace(language_code="ja", name="キャッシュ済みリビング"),
    ]
    obj = SimpleNamespace(
      name="living",
      locals=SimpleNamespace(all=fail_if_called),
      _prefetched_objects_cache={"locals": cached_rows},
    )

    self.assertEqual(resolve_localized_name(obj, lang="ja"), "キャッシュ済みリビング")


class ResolveLocalizedNameDbTests(TestCase):
  def setUp(self):
    self.category = IrCategory.objects.create(name="照明", priority=10)
    self.command = IrCommand.objects.create(
      category=self.category,
      name="light_on",
      payload="IR_ON",
      priority=10,
    )
    LocalizedIrCommand.objects.create(
      command=self.command,
      language_code="ja",
      name="照明ON",
    )
    self.room = Room.objects.create(
      code="living",
      name="living",
      priority=10,
      is_active=True,
    )
    LocalizedRoom.objects.create(
      room=self.room,
      language_code="ja",
      name="リビング",
    )

  @override_settings(LANGUAGE_CODE="ja")
  def test_uses_active_django_translation_language_when_lang_is_omitted(self):
    # Respect active translation language when lang is not explicitly passed.
    with patch("irhubs.utils.i18n.get_language", return_value="ja"):
      self.assertEqual(resolve_localized_name(self.room), "リビング")
      self.assertEqual(resolve_localized_name(self.command), "照明ON")
