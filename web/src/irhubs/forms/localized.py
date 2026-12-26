from django.forms import BaseInlineFormSet, inlineformset_factory
from django.utils.translation import gettext_lazy

from irhubs.models import (
  ActionType,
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


class UniqueLanguageInlineFormSet(BaseInlineFormSet):
  # Prevent duplicate language_code rows for the same parent record.
  def clean(self):
    super().clean()
    if any(self.errors):
      return

    seen_languages = set()
    for form in self.forms:
      if not hasattr(form, "cleaned_data") or not form.cleaned_data:
        continue
      if form.cleaned_data.get("DELETE"):
        continue
      lang_code = form.cleaned_data.get("language_code")
      if not lang_code:
        continue
      if lang_code in seen_languages:
        form.add_error("language_code", gettext_lazy("Duplicate language entry."))
      seen_languages.add(lang_code)


def build_localized_formset(parent_model, localized_model, fk_name, extra=1):
  return inlineformset_factory(
    parent_model,
    localized_model,
    fk_name=fk_name,
    fields=["language_code", "name"],
    formset=UniqueLanguageInlineFormSet,
    extra=extra,
    can_delete=True,
  )


RoomLocalizedFormSet = build_localized_formset(Room, LocalizedRoom, "room")
TargetDeviceLocalizedFormSet = build_localized_formset(
  TargetDevice, LocalizedTargetDevice, "target_device"
)
ActionTypeLocalizedFormSet = build_localized_formset(
  ActionType, LocalizedActionType, "action_type"
)
IrCategoryLocalizedFormSet = build_localized_formset(
  IrCategory, LocalizedIrCategory, "category"
)
IrCommandLocalizedFormSet = build_localized_formset(
  IrCommand, LocalizedIrCommand, "command"
)
