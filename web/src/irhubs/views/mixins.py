from django.core.exceptions import PermissionDenied
from django.contrib import messages
from django.shortcuts import redirect
from django.db.models import ProtectedError
from django.db import transaction
from django.utils.translation import gettext_lazy

class AuthenticatedForbiddenMixin:
  # Raise 403 instead of redirecting unauthenticated users to the login page.
  def dispatch(self, request, *args, **kwargs):
    if not request.user.is_authenticated:
      raise PermissionDenied("Authentication is required.")
    return super().dispatch(request, *args, **kwargs)

class ProtectedDeleteMixin:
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

class LocalizedInlineMixin:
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
