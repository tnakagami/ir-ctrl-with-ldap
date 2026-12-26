from django import forms
from django.db import models
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy

from irhubs.models import (
  ActionType,
  AlexaCommandBinding,
  IrCategory,
  IrCommand,
  Room,
  TargetDevice,
  ControllerEndpoint,
)


class BootstrapModelFormMixin:
  # Apply Bootstrap 5.3 classes consistently across all irhubs forms.
  def __init__(self, *args, **kwargs):
    super().__init__(*args, **kwargs)
    for field in self.fields.values():
      widget = field.widget
      input_type = getattr(widget, "input_type", None)
      if input_type == "checkbox":
        widget.attrs["class"] = _merge_css_class(widget.attrs.get("class"), "form-check-input")
      elif isinstance(widget, forms.Select):
        widget.attrs["class"] = _merge_css_class(widget.attrs.get("class"), "form-select")
      else:
        widget.attrs["class"] = _merge_css_class(widget.attrs.get("class"), "form-control")


def _merge_css_class(existing, new_class):
  classes = (existing or "").split()
  if new_class not in classes:
    classes.append(new_class)
  return " ".join(classes)


class RoomForm(BootstrapModelFormMixin, forms.ModelForm):
  class Meta:
    model = Room
    fields = ["code", "name", "priority", "is_active"]
    labels = {
      "code": gettext_lazy("Code"),
      "name": gettext_lazy("Default Name"),
      "priority": gettext_lazy("Priority"),
      "is_active": gettext_lazy("Active"),
    }


class TargetDeviceForm(BootstrapModelFormMixin, forms.ModelForm):
  class Meta:
    model = TargetDevice
    fields = ["code", "name", "priority", "is_active"]


class ActionTypeForm(BootstrapModelFormMixin, forms.ModelForm):
  class Meta:
    model = ActionType
    fields = ["code", "name", "priority", "is_active"]


class IrCategoryForm(BootstrapModelFormMixin, forms.ModelForm):
  class Meta:
    model = IrCategory
    fields = ["name", "priority"]


class IrCommandForm(BootstrapModelFormMixin, forms.ModelForm):
  class Meta:
    model = IrCommand
    fields = [
      "category",
      "name",
      "priority",
      "payload",
      "repeat_count",
      "interval_ms",
      "alexa_enabled",
    ]
    widgets = {
      "payload": forms.Textarea(attrs={"rows": 15, "class": "font-monospace"}),
    }

  def clean_payload(self):
    payload = self.cleaned_data["payload"]
    if not isinstance(payload, dict):
      raise ValidationError(gettext_lazy("Payload must be a JSON object."))
    return payload


class AlexaCommandBindingForm(BootstrapModelFormMixin, forms.ModelForm):
  class Meta:
    model = AlexaCommandBinding
    fields = [
      "room",
      "target",
      "action",
      "command",
      "endpoint",
      "priority",
      "allow_room_fallback",
      "is_active",
    ]
    labels = {
      "endpoint": gettext_lazy("Controller Endpoint"),
    }

  def __init__(self, *args, **kwargs):
    super().__init__(*args, **kwargs)

    endpoint_field = self.fields["endpoint"]
    endpoint_field.required = False
    default_ep = ControllerEndpoint.objects.filter(is_active=True, is_default=True).first()

    if default_ep is not None:
      endpoint_field.empty_label = gettext_lazy("Default endpoint (%(code)s - %(name)s)") % {"code": default_ep.code, "name": default_ep.name}
    else:
      endpoint_field.empty_label = gettext_lazy("Default (is_default / IR_CONTROLLER_URL)")

    active_q = models.Q(is_active=True)

    if self.instance and self.instance.pk and self.instance.endpoint_id:
      active_q |= models.Q(pk=self.instance.endpoint_id)

    endpoint_field.queryset = ControllerEndpoint.objects.filter(active_q).order_by("-is_default", "code", "pk")

  def clean_endpoint(self):
    endpoint = self.cleaned_data.get("endpoint")

    if endpoint is not None and not endpoint.is_active:
      raise ValidationError(gettext_lazy("Inactive endpoint cannot be assigned. Select an active endpoint or leave blank for default."))

    return endpoint

  def clean(self):
    cleaned = super().clean()
    endpoint = cleaned.get("endpoint")
    is_active = cleaned.get("is_active", True)

    if is_active and endpoint is not None and not endpoint.is_active:
      self.add_error("endpoint", gettext_lazy("Inactive endpoint cannot be used by an active binding."))

    return cleaned