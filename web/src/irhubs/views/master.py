from django.contrib import messages
from django.db.models import ProtectedError
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView
from django.core.exceptions import PermissionDenied

from irhubs.forms.master import (
  ActionTypeForm,
  AlexaCommandBindingForm,
  IrCategoryForm,
  IrCommandForm,
  RoomForm,
  TargetDeviceForm,
)
from irhubs.models import (
  ActionType,
  AlexaCommandBinding,
  IrCategory,
  IrCommand,
  Room,
  TargetDevice,
)
from .mixins import AuthenticatedForbiddenMixin


class _ProtectedDeleteMixin:
  # Catch foreign-key protection errors on POST delete and redirect to the list view.
  protected_error_message = gettext_lazy("Cannot delete because it is referenced by other records.")
  deleted_message = gettext_lazy("Deleted successfully.")

  def get(self, request, *args, **kwargs):
    raise PermissionDenied("DELETE requires POST.")

  def head(self, request, *args, **kwargs):
    raise PermissionDenied("DELETE requires POST.")

  def post(self, request, *args, **kwargs):
    self.object = self.get_object()
    try:
      response = super().post(request, *args, **kwargs)
    except ProtectedError:
      messages.error(self.request, str(self.protected_error_message))
      return redirect(self.success_url)
    messages.success(self.request, str(self.deleted_message))
    return response


# --- Category ---


class CategoryListView(AuthenticatedForbiddenMixin, ListView):
  model = IrCategory
  template_name = "irhubs/category_list.html"
  context_object_name = "categories"
  ordering = ["priority", "name"]


class CategoryCreateView(AuthenticatedForbiddenMixin, CreateView):
  model = IrCategory
  form_class = IrCategoryForm
  template_name = "irhubs/category_form.html"
  success_url = reverse_lazy("irhubs:category_list")

  def form_valid(self, form):
    response = super().form_valid(form)
    messages.success(self.request, str(gettext_lazy("Category created.")))
    return response


class CategoryUpdateView(AuthenticatedForbiddenMixin, UpdateView):
  model = IrCategory
  form_class = IrCategoryForm
  template_name = "irhubs/category_form.html"
  success_url = reverse_lazy("irhubs:category_list")

  def form_valid(self, form):
    response = super().form_valid(form)
    messages.success(self.request, str(gettext_lazy("Category updated.")))
    return response


class CategoryDeleteView(AuthenticatedForbiddenMixin, _ProtectedDeleteMixin, DeleteView):
  model = IrCategory
  success_url = reverse_lazy("irhubs:category_list")
  protected_error_message = gettext_lazy("Cannot delete category while referenced by commands.")
  deleted_message = gettext_lazy("Category deleted.")


# --- Room ---


class RoomListView(AuthenticatedForbiddenMixin, ListView):
  model = Room
  template_name = "irhubs/room_list.html"
  context_object_name = "rooms"
  ordering = ["priority", "code"]


class RoomCreateView(AuthenticatedForbiddenMixin, CreateView):
  model = Room
  form_class = RoomForm
  template_name = "irhubs/room_form.html"
  success_url = reverse_lazy("irhubs:room_list")

  def form_valid(self, form):
    response = super().form_valid(form)
    messages.success(self.request, str(gettext_lazy("Room created.")))
    return response


class RoomUpdateView(AuthenticatedForbiddenMixin, UpdateView):
  model = Room
  form_class = RoomForm
  template_name = "irhubs/room_form.html"
  success_url = reverse_lazy("irhubs:room_list")

  def form_valid(self, form):
    response = super().form_valid(form)
    messages.success(self.request, str(gettext_lazy("Room updated.")))
    return response


class RoomDeleteView(AuthenticatedForbiddenMixin, _ProtectedDeleteMixin, DeleteView):
  model = Room
  success_url = reverse_lazy("irhubs:room_list")
  protected_error_message = gettext_lazy("Cannot delete room while referenced by other records.")
  deleted_message = gettext_lazy("Room deleted.")


# --- TargetDevice ---


class TargetDeviceListView(AuthenticatedForbiddenMixin, ListView):
  model = TargetDevice
  template_name = "irhubs/target_device_list.html"
  context_object_name = "target_devices"
  ordering = ["priority", "code"]


class TargetDeviceCreateView(AuthenticatedForbiddenMixin, CreateView):
  model = TargetDevice
  form_class = TargetDeviceForm
  template_name = "irhubs/target_device_form.html"
  success_url = reverse_lazy("irhubs:target_device_list")

  def form_valid(self, form):
    response = super().form_valid(form)
    messages.success(self.request, str(gettext_lazy("Target device created.")))
    return response


class TargetDeviceUpdateView(AuthenticatedForbiddenMixin, UpdateView):
  model = TargetDevice
  form_class = TargetDeviceForm
  template_name = "irhubs/target_device_form.html"
  success_url = reverse_lazy("irhubs:target_device_list")

  def form_valid(self, form):
    response = super().form_valid(form)
    messages.success(self.request, str(gettext_lazy("Target device updated.")))
    return response


class TargetDeviceDeleteView(AuthenticatedForbiddenMixin, _ProtectedDeleteMixin, DeleteView):
  model = TargetDevice
  success_url = reverse_lazy("irhubs:target_device_list")
  protected_error_message = gettext_lazy(
    "Cannot delete target device while referenced by other records."
  )
  deleted_message = gettext_lazy("Target device deleted.")


# --- ActionType ---


class ActionListView(AuthenticatedForbiddenMixin, ListView):
  model = ActionType
  template_name = "irhubs/action_list.html"
  context_object_name = "actions"
  ordering = ["priority", "code"]


class ActionCreateView(AuthenticatedForbiddenMixin, CreateView):
  model = ActionType
  form_class = ActionTypeForm
  template_name = "irhubs/action_form.html"
  success_url = reverse_lazy("irhubs:action_list")

  def form_valid(self, form):
    response = super().form_valid(form)
    messages.success(self.request, str(gettext_lazy("Action created.")))
    return response


class ActionUpdateView(AuthenticatedForbiddenMixin, UpdateView):
  model = ActionType
  form_class = ActionTypeForm
  template_name = "irhubs/action_form.html"
  success_url = reverse_lazy("irhubs:action_list")

  def form_valid(self, form):
    response = super().form_valid(form)
    messages.success(self.request, str(gettext_lazy("Action updated.")))
    return response


class ActionDeleteView(AuthenticatedForbiddenMixin, _ProtectedDeleteMixin, DeleteView):
  model = ActionType
  success_url = reverse_lazy("irhubs:action_list")
  protected_error_message = gettext_lazy("Cannot delete action while referenced by other records.")
  deleted_message = gettext_lazy("Action deleted.")


# --- IrCommand ---


class CommandMasterListView(AuthenticatedForbiddenMixin, ListView):
  model = IrCommand
  template_name = "irhubs/command_master_list.html"
  context_object_name = "commands"
  ordering = ["category", "priority", "name"]

  def get_queryset(self):
    # Preload category to avoid N+1 queries when rendering command rows.
    return super().get_queryset().select_related("category")


class CommandMasterCreateView(AuthenticatedForbiddenMixin, CreateView):
  model = IrCommand
  form_class = IrCommandForm
  template_name = "irhubs/command_form.html"
  success_url = reverse_lazy("irhubs:command_master_list")

  def form_valid(self, form):
    response = super().form_valid(form)
    messages.success(self.request, str(gettext_lazy("Command created.")))
    return response


class CommandMasterUpdateView(AuthenticatedForbiddenMixin, UpdateView):
  model = IrCommand
  form_class = IrCommandForm
  template_name = "irhubs/command_form.html"
  success_url = reverse_lazy("irhubs:command_master_list")

  def form_valid(self, form):
    response = super().form_valid(form)
    messages.success(self.request, str(gettext_lazy("Command updated.")))
    return response


class CommandMasterDeleteView(AuthenticatedForbiddenMixin, _ProtectedDeleteMixin, DeleteView):
  model = IrCommand
  success_url = reverse_lazy("irhubs:command_master_list")
  protected_error_message = gettext_lazy(
    "Cannot delete command while referenced by Alexa bindings."
  )
  deleted_message = gettext_lazy("Command deleted.")


# --- AlexaCommandBinding ---


class AlexaBindingListView(AuthenticatedForbiddenMixin, ListView):
  model = AlexaCommandBinding
  template_name = "irhubs/alexa_binding_list.html"
  context_object_name = "bindings"
  ordering = ["priority", "pk"]

  def get_queryset(self):
    return (
      super()
      .get_queryset()
      .select_related("room", "target", "action", "command")
    )


class AlexaBindingCreateView(AuthenticatedForbiddenMixin, CreateView):
  model = AlexaCommandBinding
  form_class = AlexaCommandBindingForm
  template_name = "irhubs/alexa_binding_form.html"
  success_url = reverse_lazy("irhubs:alexa_binding_list")

  def form_valid(self, form):
    response = super().form_valid(form)
    messages.success(self.request, str(gettext_lazy("Alexa binding created.")))
    return response


class AlexaBindingUpdateView(AuthenticatedForbiddenMixin, UpdateView):
  model = AlexaCommandBinding
  form_class = AlexaCommandBindingForm
  template_name = "irhubs/alexa_binding_form.html"
  success_url = reverse_lazy("irhubs:alexa_binding_list")

  def form_valid(self, form):
    response = super().form_valid(form)
    messages.success(self.request, str(gettext_lazy("Alexa binding updated.")))
    return response


class AlexaBindingDeleteView(AuthenticatedForbiddenMixin, _ProtectedDeleteMixin, DeleteView):
  model = AlexaCommandBinding
  success_url = reverse_lazy("irhubs:alexa_binding_list")
  protected_error_message = gettext_lazy(
    "Cannot delete Alexa binding while referenced by other records."
  )
  deleted_message = gettext_lazy("Alexa binding deleted.")
