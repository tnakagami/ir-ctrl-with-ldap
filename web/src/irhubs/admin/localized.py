from django.contrib import admin
from irhubs.models import (
  LocalizedActionType,
  LocalizedIrCategory,
  LocalizedIrCommand,
  LocalizedRoom,
  LocalizedTargetDevice,
  LocalizedControllerEndpoint,
)


class LocalizedRoomInline(admin.TabularInline):
  model = LocalizedRoom
  extra = 0
  fields = ("language_code", "name")


class LocalizedTargetDeviceInline(admin.TabularInline):
  model = LocalizedTargetDevice
  extra = 0
  fields = ("language_code", "name")


class LocalizedActionTypeInline(admin.TabularInline):
  model = LocalizedActionType
  extra = 0
  fields = ("language_code", "name")


class LocalizedIrCategoryInline(admin.TabularInline):
  model = LocalizedIrCategory
  extra = 0
  fields = ("language_code", "name")


class LocalizedIrCommandInline(admin.TabularInline):
  model = LocalizedIrCommand
  extra = 0
  fields = ("language_code", "name")

class LocalizedControllerEndpointInline(admin.TabularInline):
  model = LocalizedControllerEndpoint
  extra = 0
  fields = ("language_code", "name")
