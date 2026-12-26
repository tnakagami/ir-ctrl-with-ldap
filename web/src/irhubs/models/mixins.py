from django.utils.translation import get_language


class LocalizedNameMixin:
  localized_relation_name = "locals"
  fallback_attr = "name"

  def _fallback_name(self):
    value = getattr(self, self.fallback_attr, None)

    if value:
      return str(value)

    code = getattr(self, "code", None)

    if code:
      return str(code)

    return f"{self.__class__.__name__}:{getattr(self, 'pk', '-')}"

  def localized_name(self, lang_code=None):
    target = (lang_code or get_language() or "").lower()
    relation = getattr(self, self.localized_relation_name, None)

    if relation is None:
      return self._fallback_name()

    entries = list(relation.all())

    if target:
      for entry in entries:
        code = (entry.language_code or "").lower()

        if code == target:
          return entry.name

      base_lang = target.split("-")[0]

      for entry in entries:
        code = (entry.language_code or "").lower()

        if code.split("-")[0] == base_lang:
          return entry.name

    for entry in entries:
      code = (entry.language_code or "").lower()

      if code.startswith("ja"):
        return entry.name

    return self._fallback_name()
