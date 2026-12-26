from django import forms
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy
from irhubs.models import ControllerEndpoint


class ControllerEndpointForm(forms.ModelForm):
  class Meta:
    model = ControllerEndpoint
    fields = [
      "code",
      "name",
      "scheme",
      "host",
      "port",
      "base_path",
      "timeout_sec",
      "is_active",
      "is_default",
    ]
    widgets = {
      "code": forms.TextInput(attrs={"class": "form-control", "placeholder": "living-rpi"}),
      "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Living Room IR Hub"}),
      "scheme": forms.Select(attrs={"class": "form-select"}),
      "host": forms.TextInput(attrs={"class": "form-control", "placeholder": "192.168.1.50"}),
      "port": forms.NumberInput(attrs={"class": "form-control", "min": 1024, "max": 65535}),
      "base_path": forms.TextInput(attrs={"class": "form-control", "placeholder": "/controller"}),
      "timeout_sec": forms.NumberInput(attrs={"class": "form-control", "step": "0.1", "min": "0.5", "max": "30.0"}),
      "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
      "is_default": forms.CheckboxInput(attrs={"class": "form-check-input"}),
    }

  def clean_host(self):
    host = (self.cleaned_data.get("host") or "").strip()

    if "://" in host or "/" in host:
      raise ValidationError(gettext_lazy("Enter host or IP only, without scheme or path."))

    return host

  def clean_base_path(self):
    path = (self.cleaned_data.get("base_path") or "").strip()

    if not path:
      return ""

    if not path.startswith("/"):
      path = "/" + path

    return path.rstrip("/")

  def clean(self):
    cleaned = super().clean()

    if cleaned.get("is_default") and cleaned.get("is_active") is False:
      raise ValidationError(gettext_lazy("An inactive endpoint cannot be set as default."))

    return cleaned
