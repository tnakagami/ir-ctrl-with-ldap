from django.db import models
from django.utils.translation import gettext_lazy
from utils.models import BaseModel
from .mixins import LocalizedNameMixin


class IrCategory(LocalizedNameMixin, BaseModel):
  name = models.CharField(
    gettext_lazy("Category"),
    max_length=64,
    unique=True,
  )
  priority = models.PositiveIntegerField(
    gettext_lazy("Priority"),
    default=100,
    db_index=True,
  )

  class Meta:
    ordering = ["priority", "name"]
    verbose_name = gettext_lazy("IR Category")
    verbose_name_plural = gettext_lazy("IR Categories")

  def __str__(self):
    return self.localized_name()

  def has_update_permission(self, user):
    return bool(user and user.is_active and (user.is_staff or user.is_superuser))


class IrCommand(LocalizedNameMixin, BaseModel):
  category = models.ForeignKey(
    IrCategory,
    on_delete=models.PROTECT,
    verbose_name=gettext_lazy("Category"),
    related_name="commands",
  )
  name = models.CharField(
    gettext_lazy("Command"),
    max_length=100,
  )
  priority = models.PositiveIntegerField(
    gettext_lazy("Priority"),
    default=100,
    db_index=True,
  )
  payload = models.JSONField(
    gettext_lazy("Payload"),
    default=dict,
    blank=True,
  )
  repeat_count = models.PositiveIntegerField(
    gettext_lazy("Repeat count"),
    default=1,
  )
  interval_ms = models.PositiveIntegerField(
    gettext_lazy("Interval (ms)"),
    default=0,
  )
  alexa_enabled = models.BooleanField(
    gettext_lazy("Alexa enabled"),
    default=True,
  )

  class Meta:
    ordering = ["category__priority", "category__name", "priority", "name"]
    verbose_name = gettext_lazy("IR Command")
    verbose_name_plural = gettext_lazy("IR Commands")

  def __str__(self):
    return f"[{self.category}] {self.localized_name()}"

  def has_update_permission(self, user):
    return bool(user and user.is_active and (user.is_staff or user.is_superuser))
