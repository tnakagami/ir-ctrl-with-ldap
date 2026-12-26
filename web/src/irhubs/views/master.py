from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import ProtectedError
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from irhubs.forms.localized import (
  ActionTypeLocalizedFormSet,
  IrCategoryLocalizedFormSet,
  IrCommandLocalizedFormSet,
  RoomLocalizedFormSet,
  TargetDeviceLocalizedFormSet,
)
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
from users.views import Index
from utils.views import DjangoBreadcrumbsMixin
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


class _LocalizedInlineMixin:
  # Attach an inline formset for localized names to CreateView/UpdateView.
  formset_class = None

  def _resolve_target_object(self):
    if getattr(self, "object", None) is not None:
      return self.object
    if hasattr(self, "get_object") and self.kwargs.get(self.pk_url_kwarg):
      self.object = self.get_object()
      return self.object
    return None

  def _build_formset(self, instance, data=None, files=None):
    kwargs = {"instance": instance}
    if data is not None:
      kwargs["data"] = data
    if files is not None:
      kwargs["files"] = files
    return self.formset_class(**kwargs)

  def get_context_data(self, **kwargs):
    context = super().get_context_data(**kwargs)
    if "localized_formset" not in context:
      instance = getattr(self, "object", None)
      context["localized_formset"] = self._build_formset(instance)
    return context

  def post(self, request, *args, **kwargs):
    self.object = self._resolve_target_object()
    form = self.get_form()
    formset = self._build_formset(self.object, data=request.POST, files=request.FILES)
    if form.is_valid() and formset.is_valid():
      return self.form_valid(form, formset)
    return self.form_invalid(form, formset)

  def form_valid(self, form, formset):
    with transaction.atomic():
      self.object = form.save()
      formset.instance = self.object
      formset.save()
    return redirect(self.get_success_url())

  def form_invalid(self, form, formset):
    return self.render_to_response(
      self.get_context_data(form=form, localized_formset=formset)
    )


# --- Category ---


class CategoryListView(DjangoBreadcrumbsMixin, ListView):
  model = IrCategory
  template_name = "irhubs/category_list.html"
  context_object_name = "categories"
  ordering = ["priority", "name"]
  crumbles = DjangoBreadcrumbsMixin.get_target_crumbles(
    url_name="irhubs:category_list",
    title=gettext_lazy("Categories"),
    parent_view_class=Index,
  )


class CategoryCreateView(AuthenticatedForbiddenMixin, DjangoBreadcrumbsMixin, _LocalizedInlineMixin, CreateView):
  model = IrCategory
  form_class = IrCategoryForm
  formset_class = IrCategoryLocalizedFormSet
  template_name = "irhubs/category_form.html"
  success_url = reverse_lazy("irhubs:category_list")
  crumbles = DjangoBreadcrumbsMixin.get_target_crumbles(
    url_name="irhubs:category_create",
    title=gettext_lazy("New Category"),
    parent_view_class=CategoryListView,
  )

  def form_valid(self, form, formset):
    super().form_valid(form, formset)
    messages.success(self.request, str(gettext_lazy("Category created.")))
    return redirect(self.get_success_url())


class CategoryUpdateView(AuthenticatedForbiddenMixin, DjangoBreadcrumbsMixin, _LocalizedInlineMixin, UpdateView):
  model = IrCategory
  form_class = IrCategoryForm
  formset_class = IrCategoryLocalizedFormSet
  template_name = "irhubs/category_form.html"
  success_url = reverse_lazy("irhubs:category_list")
  crumbles = DjangoBreadcrumbsMixin.get_target_crumbles(
    url_name="irhubs:category_update",
    title=gettext_lazy("Edit Category"),
    parent_view_class=CategoryListView,
    url_keys=['pk'],
  )

  def form_valid(self, form, formset):
    super().form_valid(form, formset)
    messages.success(self.request, str(gettext_lazy("Category updated.")))
    return redirect(self.get_success_url())


class CategoryDeleteView(AuthenticatedForbiddenMixin, _ProtectedDeleteMixin, DeleteView):
  model = IrCategory
  success_url = reverse_lazy("irhubs:category_list")
  protected_error_message = gettext_lazy("Cannot delete category while referenced by commands.")
  deleted_message = gettext_lazy("Category deleted.")


# --- Room ---


class RoomListView(DjangoBreadcrumbsMixin, ListView):
  model = Room
  template_name = "irhubs/room_list.html"
  context_object_name = "rooms"
  ordering = ["priority", "code"]
  crumbles = DjangoBreadcrumbsMixin.get_target_crumbles(
    url_name="irhubs:room_list",
    title=gettext_lazy("Rooms"),
    parent_view_class=Index,
  )


class RoomCreateView(AuthenticatedForbiddenMixin, DjangoBreadcrumbsMixin, _LocalizedInlineMixin, CreateView):
  model = Room
  form_class = RoomForm
  formset_class = RoomLocalizedFormSet
  template_name = "irhubs/room_form.html"
  success_url = reverse_lazy("irhubs:room_list")
  crumbles = DjangoBreadcrumbsMixin.get_target_crumbles(
    url_name="irhubs:room_create",
    title=gettext_lazy("New Room"),
    parent_view_class=RoomListView,
  )

  def form_valid(self, form, formset):
    super().form_valid(form, formset)
    messages.success(self.request, str(gettext_lazy("Room created.")))
    return redirect(self.get_success_url())


class RoomUpdateView(AuthenticatedForbiddenMixin, DjangoBreadcrumbsMixin, _LocalizedInlineMixin, UpdateView):
  model = Room
  form_class = RoomForm
  formset_class = RoomLocalizedFormSet
  template_name = "irhubs/room_form.html"
  success_url = reverse_lazy("irhubs:room_list")
  crumbles = DjangoBreadcrumbsMixin.get_target_crumbles(
    url_name="irhubs:room_update",
    title=gettext_lazy("Edit Room"),
    parent_view_class=RoomListView,
    url_keys=['pk'],
  )

  def form_valid(self, form, formset):
    super().form_valid(form, formset)
    messages.success(self.request, str(gettext_lazy("Room updated.")))
    return redirect(self.get_success_url())


class RoomDeleteView(AuthenticatedForbiddenMixin, _ProtectedDeleteMixin, DeleteView):
  model = Room
  success_url = reverse_lazy("irhubs:room_list")
  protected_error_message = gettext_lazy("Cannot delete room while referenced by other records.")
  deleted_message = gettext_lazy("Room deleted.")


# --- TargetDevice ---


class TargetDeviceListView(DjangoBreadcrumbsMixin, ListView):
  model = TargetDevice
  template_name = "irhubs/target_device_list.html"
  context_object_name = "target_devices"
  ordering = ["priority", "code"]
  crumbles = DjangoBreadcrumbsMixin.get_target_crumbles(
    url_name="irhubs:target_device_list",
    title=gettext_lazy("Target Devices"),
    parent_view_class=Index,
  )


class TargetDeviceCreateView(AuthenticatedForbiddenMixin, DjangoBreadcrumbsMixin, _LocalizedInlineMixin, CreateView):
  model = TargetDevice
  form_class = TargetDeviceForm
  formset_class = TargetDeviceLocalizedFormSet
  template_name = "irhubs/target_device_form.html"
  success_url = reverse_lazy("irhubs:target_device_list")
  crumbles = DjangoBreadcrumbsMixin.get_target_crumbles(
    url_name="irhubs:target_device_create",
    title=gettext_lazy("New Target Device"),
    parent_view_class=TargetDeviceListView,
  )

  def form_valid(self, form, formset):
    super().form_valid(form, formset)
    messages.success(self.request, str(gettext_lazy("Target device created.")))
    return redirect(self.get_success_url())


class TargetDeviceUpdateView(AuthenticatedForbiddenMixin, DjangoBreadcrumbsMixin, _LocalizedInlineMixin, UpdateView):
  model = TargetDevice
  form_class = TargetDeviceForm
  formset_class = TargetDeviceLocalizedFormSet
  template_name = "irhubs/target_device_form.html"
  success_url = reverse_lazy("irhubs:target_device_list")
  crumbles = DjangoBreadcrumbsMixin.get_target_crumbles(
    url_name="irhubs:target_device_update",
    title=gettext_lazy("Edit Target Device"),
    parent_view_class=TargetDeviceListView,
    url_keys=['pk'],
  )

  def form_valid(self, form, formset):
    super().form_valid(form, formset)
    messages.success(self.request, str(gettext_lazy("Target device updated.")))
    return redirect(self.get_success_url())


class TargetDeviceDeleteView(AuthenticatedForbiddenMixin, _ProtectedDeleteMixin, DeleteView):
  model = TargetDevice
  success_url = reverse_lazy("irhubs:target_device_list")
  protected_error_message = gettext_lazy(
    "Cannot delete target device while referenced by other records."
  )
  deleted_message = gettext_lazy("Target device deleted.")


# --- ActionType ---


class ActionListView(DjangoBreadcrumbsMixin, ListView):
  model = ActionType
  template_name = "irhubs/action_list.html"
  context_object_name = "actions"
  ordering = ["priority", "code"]
  crumbles = DjangoBreadcrumbsMixin.get_target_crumbles(
    url_name="irhubs:action_list",
    title=gettext_lazy("Actions"),
    parent_view_class=Index,
  )


class ActionCreateView(AuthenticatedForbiddenMixin, DjangoBreadcrumbsMixin, _LocalizedInlineMixin, CreateView):
  model = ActionType
  form_class = ActionTypeForm
  formset_class = ActionTypeLocalizedFormSet
  template_name = "irhubs/action_form.html"
  success_url = reverse_lazy("irhubs:action_list")
  crumbles = DjangoBreadcrumbsMixin.get_target_crumbles(
    url_name="irhubs:action_create",
    title=gettext_lazy("New Action"),
    parent_view_class=ActionListView,
  )

  def form_valid(self, form, formset):
    super().form_valid(form, formset)
    messages.success(self.request, str(gettext_lazy("Action created.")))
    return redirect(self.get_success_url())


class ActionUpdateView(AuthenticatedForbiddenMixin, DjangoBreadcrumbsMixin, _LocalizedInlineMixin, UpdateView):
  model = ActionType
  form_class = ActionTypeForm
  formset_class = ActionTypeLocalizedFormSet
  template_name = "irhubs/action_form.html"
  success_url = reverse_lazy("irhubs:action_list")
  crumbles = DjangoBreadcrumbsMixin.get_target_crumbles(
    url_name="irhubs:action_update",
    title=gettext_lazy("Edit Action"),
    parent_view_class=ActionListView,
    url_keys=['pk'],
  )

  def form_valid(self, form, formset):
    super().form_valid(form, formset)
    messages.success(self.request, str(gettext_lazy("Action updated.")))
    return redirect(self.get_success_url())


class ActionDeleteView(AuthenticatedForbiddenMixin, _ProtectedDeleteMixin, DeleteView):
  model = ActionType
  success_url = reverse_lazy("irhubs:action_list")
  protected_error_message = gettext_lazy("Cannot delete action while referenced by other records.")
  deleted_message = gettext_lazy("Action deleted.")


# --- IrCommand ---


class CommandListView(DjangoBreadcrumbsMixin, ListView):
  model = IrCommand
  template_name = "irhubs/command_list.html"
  context_object_name = "commands"
  ordering = ["category", "priority", "name"]
  crumbles = DjangoBreadcrumbsMixin.get_target_crumbles(
    url_name="irhubs:command_list",
    title=gettext_lazy("Commands"),
    parent_view_class=Index,
  )

  def get_queryset(self):
    # Preload category to avoid N+1 queries when rendering command rows.
    return super().get_queryset().select_related("category")


class CommandCreateView(AuthenticatedForbiddenMixin, DjangoBreadcrumbsMixin, _LocalizedInlineMixin, CreateView):
  model = IrCommand
  form_class = IrCommandForm
  formset_class = IrCommandLocalizedFormSet
  template_name = "irhubs/command_form.html"
  success_url = reverse_lazy("irhubs:command_list")
  crumbles = DjangoBreadcrumbsMixin.get_target_crumbles(
    url_name="irhubs:command_create",
    title=gettext_lazy("New Command"),
    parent_view_class=CommandListView,
  )

  def form_valid(self, form, formset):
    super().form_valid(form, formset)
    messages.success(self.request, str(gettext_lazy("Command created.")))
    return redirect(self.get_success_url())


class CommandUpdateView(AuthenticatedForbiddenMixin, DjangoBreadcrumbsMixin, _LocalizedInlineMixin, UpdateView):
  model = IrCommand
  form_class = IrCommandForm
  formset_class = IrCommandLocalizedFormSet
  template_name = "irhubs/command_form.html"
  success_url = reverse_lazy("irhubs:command_list")
  crumbles = DjangoBreadcrumbsMixin.get_target_crumbles(
    url_name="irhubs:command_update",
    title=gettext_lazy("Edit Command"),
    parent_view_class=CommandListView,
    url_keys=['pk'],
  )

  def form_valid(self, form, formset):
    super().form_valid(form, formset)
    messages.success(self.request, str(gettext_lazy("Command updated.")))
    return redirect(self.get_success_url())


class CommandDeleteView(AuthenticatedForbiddenMixin, _ProtectedDeleteMixin, DeleteView):
  model = IrCommand
  success_url = reverse_lazy("irhubs:command_list")
  protected_error_message = gettext_lazy(
    "Cannot delete command while referenced by Alexa bindings."
  )
  deleted_message = gettext_lazy("Command deleted.")


# --- AlexaCommandBinding ---


class AlexaBindingListView(DjangoBreadcrumbsMixin, ListView):
  model = AlexaCommandBinding
  template_name = "irhubs/alexa_binding_list.html"
  context_object_name = "bindings"
  ordering = ["priority", "pk"]
  crumbles = DjangoBreadcrumbsMixin.get_target_crumbles(
    url_name="irhubs:alexa_binding_list",
    title=gettext_lazy("Alexa Bindings"),
    parent_view_class=Index,
  )

  def get_queryset(self):
    return (
      super()
      .get_queryset()
      .select_related("room", "target", "action", "command")
    )


class AlexaBindingCreateView(AuthenticatedForbiddenMixin, DjangoBreadcrumbsMixin, CreateView):
  model = AlexaCommandBinding
  form_class = AlexaCommandBindingForm
  template_name = "irhubs/alexa_binding_form.html"
  success_url = reverse_lazy("irhubs:alexa_binding_list")
  crumbles = DjangoBreadcrumbsMixin.get_target_crumbles(
    url_name="irhubs:alexa_binding_create",
    title=gettext_lazy("New Alexa Binding"),
    parent_view_class=AlexaBindingListView,
  )

  def form_valid(self, form):
    response = super().form_valid(form)
    messages.success(self.request, str(gettext_lazy("Alexa binding created.")))
    return response


class AlexaBindingUpdateView(AuthenticatedForbiddenMixin, DjangoBreadcrumbsMixin, UpdateView):
  model = AlexaCommandBinding
  form_class = AlexaCommandBindingForm
  template_name = "irhubs/alexa_binding_form.html"
  success_url = reverse_lazy("irhubs:alexa_binding_list")
  crumbles = DjangoBreadcrumbsMixin.get_target_crumbles(
    url_name="irhubs:alexa_binding_update",
    title=gettext_lazy("Edit Alexa Binding"),
    parent_view_class=AlexaBindingListView,
    url_keys=['pk'],
  )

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
