from django import forms
from django.forms import BaseInlineFormSet, inlineformset_factory
from django.utils.translation import gettext_lazy

from irhubs.models import (
  ActionType,
  ControllerEndpoint,
  IrCategory,
  IrCommand,
  LocalizedActionType,
  LocalizedControllerEndpoint,
  LocalizedIrCategory,
  LocalizedIrCommand,
  LocalizedRoom,
  LocalizedTargetDevice,
  Room,
  TargetDevice,
)


class LocalizedEntryForm(forms.ModelForm):
  # Apply Bootstrap styling consistently across all localized inline rows.
  def __init__(self, *args, **kwargs):
    super().__init__(*args, **kwargs)
    if "language_code" in self.fields:
      self.fields["language_code"].widget.attrs.setdefault(
        "class", "form-select form-select-sm"
      )
    if "name" in self.fields:
      self.fields["name"].widget.attrs.setdefault(
        "class", "form-control form-control-sm"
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
      name = (form.cleaned_data.get("name") or "").strip()

      # Ignore completely blank extra rows that are not being persisted.
      if not lang_code and not name and not form.instance.pk:
        continue

      if not lang_code:
        form.add_error("language_code", gettext_lazy("Language is required."))
        continue
      if not name:
        form.add_error("name", gettext_lazy("Localized name is required."))
        continue

      if lang_code in seen_languages:
        form.add_error("language_code", gettext_lazy("Duplicate language entry."))
      seen_languages.add(lang_code)


def build_localized_formset(parent_model, localized_model, fk_name, extra=1, can_delete=True):
  return inlineformset_factory(
    parent_model,
    localized_model,
    form=LocalizedEntryForm,
    fk_name=fk_name,
    fields=["language_code", "name"],
    formset=UniqueLanguageInlineFormSet,
    extra=extra,
    can_delete=can_delete,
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
ControllerEndpointLocalizedFormSet = build_localized_formset(
  ControllerEndpoint, LocalizedControllerEndpoint, "endpoint", can_delete=False
)