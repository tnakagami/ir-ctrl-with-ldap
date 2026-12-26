from django.urls import path

from irhubs.views import master as master_views
from irhubs.views import web as web_views

app_name = "irhubs"

urlpatterns = [
  # Web (send / portal command view)
  path("commands/", web_views.CommandListView.as_view(), name="command_list"),
  path("commands/send/<uuid:pk>/", web_views.CommandSendView.as_view(), name="command_send"),
  # Categories
  path("categories/", master_views.CategoryListView.as_view(), name="category_list"),
  path("categories/create/", master_views.CategoryCreateView.as_view(), name="category_create"),
  path("categories/edit/<uuid:pk>/", master_views.CategoryUpdateView.as_view(), name="category_update"),
  path("categories/delete/<uuid:pk>/", master_views.CategoryDeleteView.as_view(), name="category_delete"),
  # Rooms
  path("rooms/", master_views.RoomListView.as_view(), name="room_list"),
  path("rooms/create/", master_views.RoomCreateView.as_view(), name="room_create"),
  path("rooms/edit/<uuid:pk>/", master_views.RoomUpdateView.as_view(), name="room_update"),
  path("rooms/delete/<uuid:pk>/", master_views.RoomDeleteView.as_view(), name="room_delete"),
  path("rooms/localized/create/", web_views.RoomCrudView.as_view(), name="room_localized_create"),
  path("rooms/localized/edit/<uuid:pk>/", web_views.RoomCrudView.as_view(), name="room_localized_edit"),
  # Target devices
  path("devices/", master_views.TargetDeviceListView.as_view(), name="target_device_list"),
  path("devices/create/", master_views.TargetDeviceCreateView.as_view(), name="target_device_create"),
  path("devices/edit/<uuid:pk>/", master_views.TargetDeviceUpdateView.as_view(), name="target_device_update"),
  path("devices/delete/<uuid:pk>/", master_views.TargetDeviceDeleteView.as_view(), name="target_device_delete"),
  # Actions
  path("actions/", master_views.ActionListView.as_view(), name="action_list"),
  path("actions/create/", master_views.ActionCreateView.as_view(), name="action_create"),
  path("actions/edit/<uuid:pk>/", master_views.ActionUpdateView.as_view(), name="action_update"),
  path("actions/delete/<uuid:pk>/", master_views.ActionDeleteView.as_view(), name="action_delete"),
  # Commands (master CRUD)
  path("master/commands/", master_views.CommandMasterListView.as_view(), name="command_master_list"),
  path("master/commands/create/", master_views.CommandMasterCreateView.as_view(), name="command_master_create"),
  path("master/commands/edit/<uuid:pk>/", master_views.CommandMasterUpdateView.as_view(), name="command_master_update"),
  path("master/commands/delete/<uuid:pk>/", master_views.CommandMasterDeleteView.as_view(), name="command_master_delete"),
  # Alexa command bindings
  path("alexa-bindings/", master_views.AlexaBindingListView.as_view(), name="alexa_binding_list"),
  path("alexa-bindings/create/", master_views.AlexaBindingCreateView.as_view(), name="alexa_binding_create"),
  path("alexa-bindings/edit/<uuid:pk>/", master_views.AlexaBindingUpdateView.as_view(), name="alexa_binding_update"),
  path("alexa-bindings/delete/<uuid:pk>/", master_views.AlexaBindingDeleteView.as_view(), name="alexa_binding_delete"),
]
