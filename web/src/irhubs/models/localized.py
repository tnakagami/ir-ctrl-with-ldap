from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy
from utils.models import BaseModel

class LocalizedRoom(BaseModel):
  class Meta:
    constraints = [
      models.UniqueConstraint(
        fields=["room", "language_code"],
        name="unique_room_language",
      )
    ]
    verbose_name = gettext_lazy("Localized room")
    verbose_name_plural = gettext_lazy("Localized rooms")

  room = models.ForeignKey(
    "irhubs.Room",
    verbose_name=gettext_lazy("Room"),
    on_delete=models.CASCADE,
    related_name="locals",
  )
  language_code = models.CharField(
    gettext_lazy("Language code"),
    max_length=10,
    choices=settings.LANGUAGES,
  )
  name = models.CharField(
    gettext_lazy("Name"),
    max_length=64,
    help_text=gettext_lazy("Localized room name."),
  )

  def __str__(self):
    return f"{self.name} ({self.language_code})"


class LocalizedTargetDevice(BaseModel):
  class Meta:
    constraints = [
      models.UniqueConstraint(
        fields=["target_device", "language_code"],
        name="unique_target_device_language",
      )
    ]
    verbose_name = gettext_lazy("Localized target device")
    verbose_name_plural = gettext_lazy("Localized target devices")

  target_device = models.ForeignKey(
    "irhubs.TargetDevice",
    verbose_name=gettext_lazy("Target device"),
    on_delete=models.CASCADE,
    related_name="locals",
  )
  language_code = models.CharField(
    gettext_lazy("Language code"),
    max_length=10,
    choices=settings.LANGUAGES,
  )
  name = models.CharField(
    gettext_lazy("Name"),
    max_length=64,
    help_text=gettext_lazy("Localized target device name."),
  )

  def __str__(self):
    return f"{self.name} ({self.language_code})"


class LocalizedActionType(BaseModel):
  class Meta:
    constraints = [
      models.UniqueConstraint(
        fields=["action_type", "language_code"],
        name="unique_action_type_language",
      )
    ]
    verbose_name = gettext_lazy("Localized action type")
    verbose_name_plural = gettext_lazy("Localized action types")

  action_type = models.ForeignKey(
    "irhubs.ActionType",
    verbose_name=gettext_lazy("Action type"),
    on_delete=models.CASCADE,
    related_name="locals",
  )
  language_code = models.CharField(
    gettext_lazy("Language code"),
    max_length=10,
    choices=settings.LANGUAGES,
  )
  name = models.CharField(
    gettext_lazy("Name"),
    max_length=64,
    help_text=gettext_lazy("Localized action type name."),
  )

  def __str__(self):
    return f"{self.name} ({self.language_code})"


class LocalizedIrCategory(BaseModel):
  class Meta:
    constraints = [
      models.UniqueConstraint(
        fields=["category", "language_code"],
        name="unique_ir_category_language",
      )
    ]
    verbose_name = gettext_lazy("Localized IR category")
    verbose_name_plural = gettext_lazy("Localized IR categories")

  category = models.ForeignKey(
    "irhubs.IrCategory",
    verbose_name=gettext_lazy("IR category"),
    on_delete=models.CASCADE,
    related_name="locals",
  )
  language_code = models.CharField(
    gettext_lazy("Language code"),
    max_length=10,
    choices=settings.LANGUAGES,
  )
  name = models.CharField(
    gettext_lazy("Name"),
    max_length=64,
    help_text=gettext_lazy("Localized IR category name."),
  )

  def __str__(self):
    return f"{self.name} ({self.language_code})"


class LocalizedIrCommand(BaseModel):
  class Meta:
    constraints = [
      models.UniqueConstraint(
        fields=["command", "language_code"],
        name="unique_ir_command_language",
      )
    ]
    verbose_name = gettext_lazy("Localized IR command")
    verbose_name_plural = gettext_lazy("Localized IR commands")

  command = models.ForeignKey(
    "irhubs.IrCommand",
    verbose_name=gettext_lazy("IR command"),
    on_delete=models.CASCADE,
    related_name="locals",
  )
  language_code = models.CharField(
    gettext_lazy("Language code"),
    max_length=10,
    choices=settings.LANGUAGES,
  )
  name = models.CharField(
    gettext_lazy("Name"),
    max_length=100,
    help_text=gettext_lazy("Localized IR command name."),
  )

  def __str__(self):
    return f"{self.name} ({self.language_code})"


class LocalizedControllerEndpoint(BaseModel):
  class Meta:
    constraints = [
      models.UniqueConstraint(
        fields=["endpoint", "language_code"],
        name="unique_ir_endpoint_language",
      )
    ]
    verbose_name = gettext_lazy("Localized IR endpoint")
    verbose_name_plural = gettext_lazy("Localized IR endpoints")

  endpoint = models.ForeignKey(
    "irhubs.ControllerEndpoint",
    verbose_name=gettext_lazy("IR endpoint"),
    on_delete=models.CASCADE,
    related_name="locals",
  )
  language_code = models.CharField(
    gettext_lazy("Language code"),
    max_length=10,
    choices=settings.LANGUAGES,
  )
  name = models.CharField(
    gettext_lazy("Name"),
    max_length=100,
    help_text=gettext_lazy("Localized IR endpoint name."),
  )

  def __str__(self):
    return f"{self.name} ({self.language_code})"