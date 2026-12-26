from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.utils.translation import gettext, gettext_lazy
from django.views import View
from django.views.generic import TemplateView

from irhubs.models import AlexaCommandBinding, IrCommand
from irhubs.services.dispatch import dispatch_command
from irhubs.utils.i18n import resolve_localized_name
from users.views import Index
from utils.views import DjangoBreadcrumbsMixin
from .mixins import AuthenticatedForbiddenMixin


from collections import defaultdict


class RemoteControlListView(DjangoBreadcrumbsMixin, TemplateView):
  template_name = "irhubs/remote_control_list.html"
  crumbles = DjangoBreadcrumbsMixin.get_target_crumbles(
    url_name="irhubs:remote_control_list",
    title=gettext_lazy("Remote Control"),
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
      .order_by("room__name", "target__name", "action__name", "priority")
    )
    grouped = defaultdict(lambda: {"room_label": None, "items": []})

    for binding in bindings_qs:
      room_label = (
        resolve_localized_name(binding.room)
        if binding.room
        else str(gettext_lazy("Common / Unassigned"))
      )
      room_key = str(binding.room.pk) if binding.room else "__unassigned__"

      binding.target_label = resolve_localized_name(binding.target)
      binding.action_label = resolve_localized_name(binding.action)
      binding.command_label = resolve_localized_name(binding.command)

      group = grouped[room_key]
      group["room_label"] = room_label
      group["items"].append(binding)

    context["room_groups"] = list(grouped.values())
    return context



class RemoteSendView(AuthenticatedForbiddenMixin, View):
  def post(self, request, pk):
    command = get_object_or_404(IrCommand, pk=pk)
    outcome = dispatch_command(
      command,
      source="web",
      actor=request.user.get_username(),
    )
    if outcome.ok:
      messages.success(request, gettext("Sent: %(name)s") % {"name": command})
    else:
      messages.error(
        request,
        gettext("Failed: %(name)s (%(error)s)")
        % {"name": command, "error": outcome.error},
      )
    return redirect(reverse_lazy("irhubs:remote_control_list"))
