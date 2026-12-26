from django.core.exceptions import PermissionDenied


class AuthenticatedForbiddenMixin:
  # Raise 403 instead of redirecting unauthenticated users to the login page.
  def dispatch(self, request, *args, **kwargs):
    if not request.user.is_authenticated:
      raise PermissionDenied("Authentication is required.")
    return super().dispatch(request, *args, **kwargs)
