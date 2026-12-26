from django.contrib import admin
from irhubs.models import ActionType, Room, TargetDevice


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
  list_display = ("priority", "code", "name", "is_active")
  list_display_links = ("code",)
  list_editable = ("priority", "is_active")
  search_fields = ("code", "name")
  ordering = ("priority", "code")


@admin.register(TargetDevice)
class TargetDeviceAdmin(admin.ModelAdmin):
  list_display = ("priority", "code", "name", "is_active")
  list_display_links = ("code",)
  list_editable = ("priority", "is_active")
  search_fields = ("code", "name")
  ordering = ("priority", "code")


@admin.register(ActionType)
class ActionTypeAdmin(admin.ModelAdmin):
  list_display = ("priority", "code", "name", "is_active")
  list_display_links = ("code",)
  list_editable = ("priority", "is_active")
  search_fields = ("code", "name")
  ordering = ("priority", "code")
