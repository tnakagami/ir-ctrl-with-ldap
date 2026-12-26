from collections import defaultdict
from django.db import models
from django.utils.translation import gettext_lazy
from utils.models import BaseModel


class AlexaCommandBindingQuerySet(models.QuerySet):
  def ordered_for_display(self):
    # Sort by room, target, action, and binding priorities without relying on UUID ordering.
    return (
      self.select_related("room", "target", "action", "command", "command__category")
      .order_by(
        "room__priority",
        "room__code",
        "target__priority",
        "target__code",
        "action__priority",
        "action__code",
        "priority",
        "updated_at",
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
