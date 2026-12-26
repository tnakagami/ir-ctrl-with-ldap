from collections import defaultdict
from django.db import models
from django.utils.translation import get_language, gettext_lazy

from irhubs.utils.i18n import resolve_localized_name


class AlexaCommandBindingQuerySet(models.QuerySet):
  def with_localized_relations(self):
    # Fetch FKs and localized rows in bounded queries to avoid N+1.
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
    )

  def grouped_for_display(self, language_code=None):
    # Group active bindings by room, target, and priority while preserving display order.
    active_lang = language_code or get_language()
    bindings = list(
      self.filter(is_active=True)
      .with_localized_relations()
      .order_by(
        "room__priority",
        "room__code",
        "target__priority",
        "target__code",
        "action__priority",
        "priority",
        "id",
      )
    )

    room_buckets = {}
    for binding in bindings:
      room_key = binding.room_id or "default"
      if room_key not in room_buckets:
        if binding.room is None:
          room_label = str(gettext_lazy("Default Room"))
        else:
          room_label = resolve_localized_name(binding.room, language_code=active_lang)
        room_buckets[room_key] = {
          "room": binding.room,
          "room_label": room_label,
          "targets": {},
        }

      target_map = room_buckets[room_key]["targets"]
      target_key = binding.target_id
      if target_key not in target_map:
        target_map[target_key] = {
          "target": binding.target,
          "target_label": resolve_localized_name(binding.target, language_code=active_lang),
          "items": [],
        }

      # Attach resolved labels for template rendering without extra queries.
      binding.action_label = resolve_localized_name(binding.action, language_code=active_lang)
      binding.command_label = resolve_localized_name(binding.command, language_code=active_lang)
      target_map[target_key]["items"].append(binding)

    rooms_view = []
    for bucket in room_buckets.values():
      rooms_view.append({
        "room": bucket["room"],
        "room_label": bucket["room_label"],
        "targets": list(bucket["targets"].values()),
      })
    return rooms_view
