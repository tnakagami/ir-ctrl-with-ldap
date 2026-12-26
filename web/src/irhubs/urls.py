from django.urls import path

from irhubs import views

app_name = "irhubs"

urlpatterns = [
  # Remote control & dispatch
  path("remote/", views.RemoteControlListView.as_view(), name="remote_control_list"),
  path("remote/send/<uuid:pk>/", views.RemoteSendView.as_view(), name="remote_send"),
  # Categories
  path("categories/", views.CategoryListView.as_view(), name="category_list"),
  path("categories/create/", views.CategoryCreateView.as_view(), name="category_create"),
  path("categories/edit/<uuid:pk>/", views.CategoryUpdateView.as_view(), name="category_update"),
  path("categories/delete/<uuid:pk>/", views.CategoryDeleteView.as_view(), name="category_delete"),
  # Rooms
  path("rooms/", views.RoomListView.as_view(), name="room_list"),
  path("rooms/create/", views.RoomCreateView.as_view(), name="room_create"),
  path("rooms/edit/<uuid:pk>/", views.RoomUpdateView.as_view(), name="room_update"),
  path("rooms/delete/<uuid:pk>/", views.RoomDeleteView.as_view(), name="room_delete"),
  # Target devices
  path("devices/", views.TargetDeviceListView.as_view(), name="target_device_list"),
  path("devices/create/", views.TargetDeviceCreateView.as_view(), name="target_device_create"),
  path("devices/edit/<uuid:pk>/", views.TargetDeviceUpdateView.as_view(), name="target_device_update"),
  path("devices/delete/<uuid:pk>/", views.TargetDeviceDeleteView.as_view(), name="target_device_delete"),
  # Actions
  path("actions/", views.ActionListView.as_view(), name="action_list"),
  path("actions/create/", views.ActionCreateView.as_view(), name="action_create"),
  path("actions/edit/<uuid:pk>/", views.ActionUpdateView.as_view(), name="action_update"),
  path("actions/delete/<uuid:pk>/", views.ActionDeleteView.as_view(), name="action_delete"),
  # Commands
  path("commands/", views.CommandListView.as_view(), name="command_list"),
  path("commands/create/", views.CommandCreateView.as_view(), name="command_create"),
  path("commands/edit/<uuid:pk>/", views.CommandUpdateView.as_view(), name="command_update"),
  path("commands/delete/<uuid:pk>/", views.CommandDeleteView.as_view(), name="command_delete"),
  # Alexa command bindings
  path("alexa-bindings/", views.AlexaBindingListView.as_view(), name="alexa_binding_list"),
  path("alexa-bindings/create/", views.AlexaBindingCreateView.as_view(), name="alexa_binding_create"),
  path("alexa-bindings/edit/<uuid:pk>/", views.AlexaBindingUpdateView.as_view(), name="alexa_binding_update"),
  path("alexa-bindings/delete/<uuid:pk>/", views.AlexaBindingDeleteView.as_view(), name="alexa_binding_delete"),
  # Endpoints
  path("endpoints/", views.ControllerEndpointListView.as_view(), name="endpoint_list"),
  path("endpoints/new/", views.ControllerEndpointCreateView.as_view(), name="endpoint_create"),
  path("endpoints/edit/<uuid:pk>/", views.ControllerEndpointUpdateView.as_view(), name="endpoint_update"),
  path("endpoints/set-default/<uuid:pk>/", views.ControllerEndpointSetDefaultView.as_view(), name="endpoint_set_default"),
]
