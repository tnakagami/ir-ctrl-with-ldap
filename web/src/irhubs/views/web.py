from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils.translation import gettext, gettext_lazy
from django.views import View
from django.views.generic import TemplateView

from irhubs.forms import (
  ActionTypeForm,
  ActionTypeLocalizedFormSet,
  IrCategoryForm,
  IrCategoryLocalizedFormSet,
  IrCommandForm,
  IrCommandLocalizedFormSet,
  RoomForm,
  RoomLocalizedFormSet,
  TargetDeviceForm,
  TargetDeviceLocalizedFormSet,
)
from irhubs.models import (
  ActionType,
  AlexaCommandBinding,
  IrCategory,
  IrCommand,
  Room,
  TargetDevice,
)
from irhubs.services.dispatch import dispatch_command
from irhubs.utils.i18n import resolve_localized_name
from users.views import Index
from utils.views import DjangoBreadcrumbsMixin
from .mixins import AuthenticatedForbiddenMixin


class CommandListView(DjangoBreadcrumbsMixin, TemplateView):
  template_name = "irhubs/command_list.html"
  crumbles = DjangoBreadcrumbsMixin.get_target_crumbles(
    url_name="irhubs:command_list",
    title=gettext_lazy("IR Commands"),
    parent_view_class=Index,
  )

  def get_context_data(self, **kwargs):
    context = super().get_context_data(**kwargs)

    bindings_qs = (
      AlexaCommandBinding.objects.select_related(
        "room",
        "target",
        "action",
        "command",
      )
      .prefetch_related(
        "room__locals",
        "target__locals",
        "action__locals",
        "command__locals",
      )
      .order_by("room__name", "target__name", "action__name")
    )

    bindings = []
    for binding in bindings_qs:
      binding.room_label = (
        resolve_localized_name(binding.room) if binding.room else None
      )
      binding.target_label = resolve_localized_name(binding.target)
      binding.action_label = resolve_localized_name(binding.action)
      binding.command_label = resolve_localized_name(binding.command)
      bindings.append(binding)

    context["bindings"] = bindings
    return context


class CommandSendView(AuthenticatedForbiddenMixin, View):
  def post(self, request, pk):
    command = get_object_or_404(IrCommand, pk=pk)
    outcome = dispatch_command(command, source="web", actor=request.user.get_username())
    if outcome.ok:
      messages.success(request, gettext("Sent: %(name)s") % {"name": command})
    else:
      messages.error(
        request,
        gettext("Failed: %(name)s (%(error)s)") % {"name": command, "error": outcome.error},
      )
    return redirect("irhubs:command_list")


class BaseLocalizedCrudView(AuthenticatedForbiddenMixin, DjangoBreadcrumbsMixin, View):
  model = None
  form_class = None
  formset_class = None
  template_name = "irhubs/entity_form.html"
  success_url = reverse_lazy("irhubs:command_list")
  entity_label = gettext_lazy("Record")

  def __init_subclass__(cls, **kwargs):
    super().__init_subclass__(**kwargs)
    if "crumbles" not in cls.__dict__ and cls.entity_label is not None:
      cls.crumbles = DjangoBreadcrumbsMixin.get_target_crumbles(
        url_name="irhubs:command_list",
        title=cls.entity_label,
        parent_view_class=CommandListView,
      )

  def get_instance(self, pk=None):
    if pk is None:
      return None
    return get_object_or_404(self.model, pk=pk)

  def _render_form(self, request, form, formset, instance):
    return render(
      request,
      self.template_name,
      {
        "form": form,
        "formset": formset,
        "instance": instance,
        "entity_label": self.entity_label,
      },
    )

  def get(self, request, pk=None):
    instance = self.get_instance(pk)
    form = self.form_class(instance=instance)
    formset = self.formset_class(instance=instance)
    return self._render_form(request, form, formset, instance)

  def post(self, request, pk=None):
    instance = self.get_instance(pk)
    form = self.form_class(request.POST, instance=instance)
    formset = self.formset_class(request.POST, instance=instance)

    if form.is_valid() and formset.is_valid():
      with transaction.atomic():
        saved = form.save()
        formset.instance = saved
        formset.save()
      msg = (
        gettext("Updated %(label)s.") % {"label": self.entity_label}
        if instance is not None
        else gettext("Created %(label)s.") % {"label": self.entity_label}
      )
      messages.success(request, msg)
      return redirect(self.success_url)

    return self._render_form(request, form, formset, instance)


class RoomCrudView(BaseLocalizedCrudView):
  model = Room
  form_class = RoomForm
  formset_class = RoomLocalizedFormSet
  entity_label = gettext_lazy("Room")


class TargetDeviceCrudView(BaseLocalizedCrudView):
  model = TargetDevice
  form_class = TargetDeviceForm
  formset_class = TargetDeviceLocalizedFormSet
  entity_label = gettext_lazy("Target Device")


class ActionTypeCrudView(BaseLocalizedCrudView):
  model = ActionType
  form_class = ActionTypeForm
  formset_class = ActionTypeLocalizedFormSet
  entity_label = gettext_lazy("Action Type")


class IrCategoryCrudView(BaseLocalizedCrudView):
  model = IrCategory
  form_class = IrCategoryForm
  formset_class = IrCategoryLocalizedFormSet
  entity_label = gettext_lazy("Category")


class IrCommandCrudView(BaseLocalizedCrudView):
  model = IrCommand
  form_class = IrCommandForm
  formset_class = IrCommandLocalizedFormSet
  entity_label = gettext_lazy("Command")
