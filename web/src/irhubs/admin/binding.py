from django.contrib import admin
from irhubs.models import AlexaCommandBinding


@admin.register(AlexaCommandBinding)
class AlexaCommandBindingAdmin(admin.ModelAdmin):
  list_display = (
    "room",
    "target",
    "action",
    "command",
    "priority",
    "allow_room_fallback",
    "is_active",
  )
  list_editable = ("priority", "allow_room_fallback", "is_active")
  list_filter = ("room", "target", "action", "allow_room_fallback", "is_active")
  search_fields = ("command__name", "room__name", "target__name")
  autocomplete_fields = ("command",)
  ordering = ("room__priority", "target__priority", "action__priority", "priority")
