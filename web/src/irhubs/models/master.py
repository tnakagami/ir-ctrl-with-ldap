from django.db import models
from django.utils.translation import gettext_lazy
from utils.models import BaseModel
from .mixins import LocalizedNameMixin


class MasterQuerySet(models.QuerySet):
  def active_ordered(self):
    # Filter active master records in priority order without relying on UUID ordering.
    return self.filter(is_active=True).order_by("priority", "code")


class Room(LocalizedNameMixin, BaseModel):
  # Canonical key matching Alexa ROOM_TYPE slot value (e.g., "bedroom", "study").
  code = models.SlugField(
    gettext_lazy("Room code"),
    max_length=32,
    unique=True,
  )
  name = models.CharField(
    gettext_lazy("Room Name"),
    max_length=64,
  )
  priority = models.PositiveIntegerField(
    gettext_lazy("Priority"),
    default=100,
    db_index=True,
  )
  is_active = models.BooleanField(
    gettext_lazy("is active"),
    default=True,
  )

  objects = MasterQuerySet.as_manager()

  class Meta:
    ordering = ["priority", "code"]
    verbose_name = gettext_lazy("Room")
    verbose_name_plural = gettext_lazy("Rooms")

  def __str__(self):
    return f"{self.localized_name()} ({self.code})"

  def has_update_permission(self, user):
    return bool(user and user.is_active and (user.is_staff or user.is_superuser))


class TargetDevice(LocalizedNameMixin, BaseModel):
  # Canonical key matching Alexa TARGET_COMMAND slot value (e.g., "light", "cooler", "heater").
  code = models.SlugField(
    gettext_lazy("Device code"),
    max_length=32,
    unique=True,
  )
  name = models.CharField(
    gettext_lazy("Target Name"),
    max_length=64,
  )
  priority = models.PositiveIntegerField(
    gettext_lazy("Priority"),
    default=100,
    db_index=True,
  )
  is_active = models.BooleanField(
    gettext_lazy("is active"),
    default=True,
  )

  objects = MasterQuerySet.as_manager()

  class Meta:
    ordering = ["priority", "code"]
    verbose_name = gettext_lazy("Target Device")
    verbose_name_plural = gettext_lazy("Target Devices")

  def __str__(self):
    return f"{self.localized_name()} ({self.code})"

  def has_update_permission(self, user):
    return bool(user and user.is_active and (user.is_staff or user.is_superuser))


class ActionType(LocalizedNameMixin, BaseModel):
  # Canonical key matching Alexa ACTION_COMMAND slot value (e.g., "on", "off", "up", "down").
  code = models.SlugField(
    gettext_lazy("Action code"),
    max_length=32,
    unique=True,
  )
  name = models.CharField(
    gettext_lazy("Action Name"),
    max_length=64,
  )
  priority = models.PositiveIntegerField(
    gettext_lazy("Priority"),
    default=100,
    db_index=True,
  )
  is_active = models.BooleanField(
    gettext_lazy("is active"),
    default=True,
  )

  objects = MasterQuerySet.as_manager()

  class Meta:
    ordering = ["priority", "code"]
    verbose_name = gettext_lazy("Action Type")
    verbose_name_plural = gettext_lazy("Action Types")

  def __str__(self):
    return f"{self.localized_name()} ({self.code})"

  def has_update_permission(self, user):
    return bool(user and user.is_active and (user.is_staff or user.is_superuser))
