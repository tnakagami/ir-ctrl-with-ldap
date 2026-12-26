from urllib.parse import urlparse
from collections import defaultdict
from decimal import Decimal
from django.core.validators import MaxValueValidator, MinValueValidator
from django.core.exceptions import ValidationError
from django.db import models
from django.utils.translation import gettext_lazy
from utils.models import BaseModel
from .mixins import LocalizedNameMixin


class ControllerEndpointQuerySet(models.QuerySet):
  def active(self):
    return self.filter(is_active=True)

  def default_active(self):
    return self.active().filter(is_default=True)

  def for_display(self):
    return self.prefetch_related("locals").order_by(
      "-is_default",
      "priority",
      "code",
      "pk",
    )

  def selectable_for_binding(self, include_pk=None):
    condition = models.Q(is_active=True)

    if include_pk:
      condition |= models.Q(pk=include_pk)

    return self.filter(condition).for_display()

class ControllerEndpoint(LocalizedNameMixin, BaseModel):
  class Scheme(models.TextChoices):
    HTTP = "http", "HTTP"
    HTTPS = "https", "HTTPS"

  code = models.SlugField(
    max_length=64,
    unique=True,
    verbose_name=gettext_lazy("Code"),
  )
  name = models.CharField(
    max_length=120,
    verbose_name=gettext_lazy("Name"),
  )
  scheme = models.CharField(
    max_length=10,
    choices=Scheme.choices,
    default=Scheme.HTTP,
    verbose_name=gettext_lazy("Scheme"),
  )
  host = models.CharField(
    max_length=255,
    verbose_name=gettext_lazy("Host"),
  )
  port = models.PositiveIntegerField(
    default=8080,
    verbose_name=gettext_lazy("Port"),
    validators=[
      MinValueValidator(1024),
      MaxValueValidator(65535),
    ],
  )
  base_path = models.CharField(
    max_length=255,
    blank=True,
    default="",
    verbose_name=gettext_lazy("Base path"),
  )
  timeout_sec = models.DecimalField(
    max_digits=4,
    decimal_places=1,
    default=Decimal("5.0"),
    validators=[
      MinValueValidator(Decimal("0.5")),
      MaxValueValidator(Decimal("15.0")),
    ],
    verbose_name=gettext_lazy("Timeout (sec)"),
  )
  priority = models.PositiveIntegerField(
    default=100,
    db_index=True,
    verbose_name=gettext_lazy("Priority"),
  )
  is_active = models.BooleanField(
    default=True,
    verbose_name=gettext_lazy("Active"),
  )
  is_default = models.BooleanField(
    default=False,
    verbose_name=gettext_lazy("Default"),
  )

  objects = ControllerEndpointQuerySet.as_manager()

  class Meta:
    ordering = ["-is_default",  "priority","code", "pk"]
    constraints = [
      models.UniqueConstraint(
        fields=["scheme", "host", "port", "base_path"],
        name="uniq_controller_endpoint_location",
      ),
      models.UniqueConstraint(
        fields=["is_default"],
        condition=models.Q(is_default=True),
        name="uniq_controller_endpoint_default",
      ),
      models.CheckConstraint(
        condition=models.Q(port__gte=1024, port__lte=65535),
        name="chk_controller_endpoint_port_range",
      ),
    ]

  def clean(self):
    super().clean()
    host = (self.host or "").strip()
    if "://" in host or "/" in host:
      raise ValidationError({"host": gettext_lazy("Enter host or IP only, without scheme or path.")})
    if not host:
      raise ValidationError({"host": gettext_lazy("Host is required.")})
    self.host = host
    path = (self.base_path or "").strip()

    if path and not path.startswith("/"):
      path = "/" + path
    self.base_path = path.rstrip("/")

  @property
  def base_url(self) -> str:
    return f"{self.scheme}://{self.host}:{self.port}{self.base_path}"

  def build_send_url(self, send_path: str = "/api/ir/send") -> str:
    normalized = send_path if send_path.startswith("/") else f"/{send_path}"
    return f"{self.base_url}{normalized}"

  def __str__(self) -> str:
    return f"{self.localized_name()} ({self.base_url})"


class AlexaCommandBindingQuerySet(models.QuerySet):
  def ordered_for_display(self):
    # Sort by room, target, action, and binding priorities without relying on UUID ordering.
    return (
      self.select_related(
        "room",
        "target",
        "action",
        "command",
        "command__category",
      )
      .prefetch_related(
        "room__locals",
        "target__locals",
        "action__locals",
        "command__locals",
        "command__category__locals",
      )
      .order_by(
        "room__priority",
        "target__priority",
        "action__priority",
        "priority",
        "room__code",
        "target__code",
        "action__code",
        "-updated_at",
      )
    )

  def grouped_for_display(self):
    # Group bindings into room -> target sections preserving QuerySet priority order.
    grouped = defaultdict(lambda: {"room": None, "targets": defaultdict(list)})

    for binding in self.ordered_for_display():
      room_key = binding.room_id
      room_entry = grouped[room_key]
      room_entry["room"] = binding.room
      room_entry["targets"][binding.target_id].append(binding)

    rooms_view = []
    for room_id, room_entry in grouped.items():
      room_obj = room_entry["room"]
      targets_view = [
        {
          "target": items[0].target,
          "items": items,
        }
        for items in room_entry["targets"].values()
      ]
      rooms_view.append(
        {
          "room_id": room_id,
          "room": room_obj,
          "room_label": room_obj.name if room_obj else gettext_lazy("Default"),
          "targets": targets_view,
        }
      )
    return rooms_view


class AlexaCommandBinding(BaseModel):
  # Null means unspecified/default room fallback binding.
  room = models.ForeignKey(
    "irhubs.Room",
    on_delete=models.PROTECT,
    null=True,
    blank=True,
    verbose_name=gettext_lazy("Bind room"),
    related_name="alexa_bindings",
  )
  target = models.ForeignKey(
    "irhubs.TargetDevice",
    on_delete=models.PROTECT,
    verbose_name=gettext_lazy("Bind device"),
    related_name="alexa_bindings",
  )
  action = models.ForeignKey(
    "irhubs.ActionType",
    on_delete=models.PROTECT,
    verbose_name=gettext_lazy("Bind action"),
    related_name="alexa_bindings",
  )
  # Multiple bindings (e.g., cooler off and heater off) can share one stop command.
  command = models.ForeignKey(
    "irhubs.IrCommand",
    on_delete=models.PROTECT,
    verbose_name=gettext_lazy("Bind command"),
    related_name="alexa_bindings",
  )
  endpoint = models.ForeignKey(
    ControllerEndpoint,
    null=True,
    blank=True,
    on_delete=models.PROTECT,
    related_name="alexa_bindings",
    verbose_name=gettext_lazy("Controller endpoint"),
  )
  priority = models.PositiveIntegerField(
    gettext_lazy("Priority"),
    default=100,
    db_index=True,
  )
  allow_room_fallback = models.BooleanField(
    gettext_lazy("Allow fallback"),
    default=False,
  )
  is_active = models.BooleanField(
    gettext_lazy("is active"),
    default=True,
  )
  updated_at = models.DateTimeField(auto_now=True)

  objects = AlexaCommandBindingQuerySet.as_manager()

  class Meta:
    ordering = [
      "room__priority",
      "room__code",
      "target__priority",
      "target__code",
      "action__priority",
      "action__code",
      "priority",
      "updated_at",
    ]
    constraints = [
      models.UniqueConstraint(
        fields=["room", "target", "action"],
        nulls_distinct=False,
        name="uniq_alexa_binding_room_target_action",
      ),
    ]

  def __str__(self):
    room_label = self.room.name if self.room else "Default"
    return f"{room_label} / {self.target.name} / {self.action.name} (p={self.priority})"

  def has_update_permission(self, user):
    return bool(user and user.is_active and (user.is_staff or user.is_superuser))
