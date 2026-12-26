from django.contrib import messages
from django.db import transaction
from django.db.models import prefetch_related_objects
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.utils.translation import gettext, gettext_lazy
from django.views import View
from django.views.generic import CreateView, ListView, UpdateView
from irhubs.forms import ControllerEndpointForm, ControllerEndpointLocalizedFormSet
from irhubs.models import ControllerEndpoint
from users.views import Index
from utils.views import DjangoBreadcrumbsMixin
from .mixins import (
  AuthenticatedForbiddenMixin,
  ProtectedDeleteMixin,
  LocalizedInlineMixin,
)


def _save_endpoint_with_default(form: ControllerEndpointForm, formset: ControllerEndpointLocalizedFormSet) -> ControllerEndpoint:
  with transaction.atomic():
    obj = form.save(commit=False)

    if obj.is_default:
      ControllerEndpoint.objects.filter(is_default=True).exclude(pk=obj.pk).update(is_default=False)
    # Update instance and many to many field
    obj.save()
    form.save_m2m()
    # Update formset
    formset.instance = obj
    formset.save()

    return obj


class ControllerEndpointListView(AuthenticatedForbiddenMixin, DjangoBreadcrumbsMixin, ListView):
  model = ControllerEndpoint
  template_name = "irhubs/endpoint_list.html"
  context_object_name = "endpoints"
  crumbles = DjangoBreadcrumbsMixin.get_target_crumbles(
    url_name="irhubs:endpoint_list",
    title=gettext_lazy("Endpoint"),
    parent_view_class=Index,
  )

  def get_queryset(self):
    return ControllerEndpoint.objects.for_display()

class ControllerEndpointCreateView(AuthenticatedForbiddenMixin, DjangoBreadcrumbsMixin, LocalizedInlineMixin, CreateView):
  model = ControllerEndpoint
  form_class = ControllerEndpointForm
  formset_class = ControllerEndpointLocalizedFormSet
  template_name = "irhubs/endpoint_form.html"
  success_url = reverse_lazy("irhubs:endpoint_list")
  crumbles = DjangoBreadcrumbsMixin.get_target_crumbles(
    url_name="irhubs:endpoint_create",
    title=gettext_lazy("New Endpoint"),
    parent_view_class=ControllerEndpointListView,
  )

  def form_valid(self, form, formset):
    obj = _save_endpoint_with_default(form, formset)
    prefetch_related_objects([obj], "locals")
    messages.success(self.request, gettext("Created endpoint: %(name)s") % {"name": obj.localized_name()})

    return redirect(self.success_url)


class ControllerEndpointUpdateView(AuthenticatedForbiddenMixin, DjangoBreadcrumbsMixin, LocalizedInlineMixin, UpdateView):
  model = ControllerEndpoint
  form_class = ControllerEndpointForm
  formset_class = ControllerEndpointLocalizedFormSet
  template_name = "irhubs/endpoint_form.html"
  success_url = reverse_lazy("irhubs:endpoint_list")
  crumbles = DjangoBreadcrumbsMixin.get_target_crumbles(
    url_name="irhubs:endpoint_update",
    title=gettext_lazy("Edit Endpoint"),
    parent_view_class=ControllerEndpointListView,
    url_keys=['pk'],
  )

  def form_valid(self, form, formset):
    obj = _save_endpoint_with_default(form, formset)
    prefetch_related_objects([obj], "locals")
    messages.success(self.request, gettext("Updated endpoint: %(name)s") % {"name": obj.localized_name()})

    return redirect(self.success_url)

class ControllerEndpointSetDefaultView(AuthenticatedForbiddenMixin, ProtectedDeleteMixin, View):
  def post(self, request, pk):
    endpoint = get_object_or_404(ControllerEndpoint, pk=pk)

    if not endpoint.is_active:
      messages.error(request, gettext("Inactive endpoint cannot be set as default."))

      return redirect(reverse_lazy("irhubs:endpoint_list"))

    with transaction.atomic():
      ControllerEndpoint.objects.filter(is_default=True).update(is_default=False)
      endpoint.is_default = True
      endpoint.save(update_fields=["is_default"])

    messages.success(request, gettext("Set default endpoint: %(name)s") % {"name": endpoint.localized_name()})

    return redirect(reverse_lazy("irhubs:endpoint_list"))