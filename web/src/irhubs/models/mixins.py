from django.utils.translation import get_language


class LocalizedNameMixin:
  localized_relation_name = "locals"
  fallback_attr = "name"

  def localized_name(self, lang_code=None):
    target = (lang_code or get_language() or "").lower()
    relation = getattr(self, self.localized_relation_name, None)
    entries = list(relation.all()) if relation is not None else []

    if target:
      for entry in entries:
        if entry.language_code.lower() == target:
          return entry.name
      base_lang = target.split("-")[0]
      for entry in entries:
        if entry.language_code.lower().split("-")[0] == base_lang:
          return entry.name

    for entry in entries:
      if entry.language_code.lower().startswith("ja"):
        return entry.name

    return getattr(self, self.fallback_attr, str(self))
