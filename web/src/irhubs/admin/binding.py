from django.contrib import admin, messages
from django.db import transaction
from django.utils.translation import gettext, gettext_lazy
from irhubs.models import (
  AlexaCommandBinding,
  ControllerEndpoint,
  LocalizedControllerEndpoint,
)


class LocalizedControllerEndpointInline(admin.TabularInline):
  model = LocalizedControllerEndpoint
  extra = 0


@admin.register(ControllerEndpoint)
class ControllerEndpointAdmin(admin.ModelAdmin):
  list_display = (
    "code",
    "name",
    "base_url",
    "priority",
    "timeout_sec",
    "is_active",
    "is_default",
  )
  list_editable = ("priority", "timeout_sec", "is_active")
  list_filter = ("scheme", "is_active", "is_default")
  search_fields = ("code", "name", "host", "base_path")
  ordering = ("-is_default", "priority", "code", "pk")
  inlines = [LocalizedControllerEndpointInline]
  actions = ["make_default"]

  fieldsets = (
    (
      None,
      {
        "fields": ("code", "name"),
      },
    ),
    (
      gettext_lazy("Connection"),
      {
        "fields": ("scheme", "host", "port", "base_path", "timeout_sec"),
      },
    ),
    (
      gettext_lazy("Status"),
      {
        "fields": ("priority", "is_active", "is_default"),
      },
    ),
  )

  def get_queryset(self, request):
    return super().get_queryset(request).prefetch_related("locals")

  def save_model(self, request, obj, form, change):
    with transaction.atomic():
      if obj.is_default:
        ControllerEndpoint.objects.filter(is_default=True).exclude(pk=obj.pk).update(is_default=False)
      super().save_model(request, obj, form, change)

  @admin.action(description=gettext_lazy("Set selected endpoint as default"))
  def make_default(self, request, queryset):
    if queryset.count() != 1:
      self.message_user(
        request,
        gettext("Select exactly one endpoint to set as default."),
        level=messages.WARNING,
      )
      return

    target = queryset.first()
    if not target.is_active:
      self.message_user(
        request,
        gettext("Inactive endpoint cannot be set as default."),
        level=messages.ERROR,
      )
      return

    with transaction.atomic():
      ControllerEndpoint.objects.filter(is_default=True).update(is_default=False)
      target.is_default = True
      target.save(update_fields=["is_default"])

    self.message_user(
      request,
      gettext("Set %(code)s as the default endpoint.") % {"code": target.code},
      level=messages.SUCCESS,
    )


@admin.register(AlexaCommandBinding)
class AlexaCommandBindingAdmin(admin.ModelAdmin):
  list_display = (
    "room",
    "target",
    "action",
    "command",
    "endpoint",
    "priority",
    "allow_room_fallback",
    "is_active",
  )
  list_editable = ("endpoint", "priority", "allow_room_fallback", "is_active")
  list_filter = ("room", "target", "action", "endpoint", "allow_room_fallback", "is_active")
  search_fields = ("command__name", "room__name", "target__name", "endpoint__code", "endpoint__name")
  autocomplete_fields = ("command", "endpoint")
  ordering = ("room__priority", "target__priority", "action__priority", "priority")

  def get_queryset(self, request):
    return super().get_queryset(request).select_related("endpoint")