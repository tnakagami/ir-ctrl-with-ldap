from django.contrib import admin
from irhubs.models import IrCategory, IrCommand


@admin.register(IrCategory)
class IrCategoryAdmin(admin.ModelAdmin):
  list_display = ("priority", "name")
  list_display_links = ("name",)
  list_editable = ("priority",)
  search_fields = ("name",)
  ordering = ("priority", "name")


@admin.register(IrCommand)
class IrCommandAdmin(admin.ModelAdmin):
  list_display = ("category", "priority", "name", "repeat_count", "interval_ms", "alexa_enabled")
  list_display_links = ("name",)
  list_editable = ("priority", "alexa_enabled")
  list_filter = ("category", "alexa_enabled")
  search_fields = ("name", "category__name")
  ordering = ("category__priority", "priority", "name")
