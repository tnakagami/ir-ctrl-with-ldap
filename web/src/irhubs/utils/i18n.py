from django.utils.translation import get_language


def resolve_localized_name(obj, *, lang=None, fallback_field="name"):
  # Resolve a localized display name with current-language, base-language, and fallback order.
  active_lang = (lang or get_language() or "").lower()
  short_lang = active_lang.split("-")[0] if active_lang else ""

  prefetched = getattr(obj, "_prefetched_objects_cache", {}) or {}
  localized_rows = prefetched.get("locals")
  if localized_rows is None:
    localized_manager = getattr(obj, "locals", None)
    if localized_manager is None:
      return getattr(obj, fallback_field, "")
    localized_rows = list(localized_manager.all())

  by_lang = {}
  for row in localized_rows:
    row_lang = (getattr(row, "language_code", "") or "").lower()
    if row_lang and row_lang not in by_lang:
      by_lang[row_lang] = row

  for candidate in (active_lang, short_lang, "ja", "en"):
    if candidate and candidate in by_lang:
      name = getattr(by_lang[candidate], "name", "")
      if name:
        return name

  return getattr(obj, fallback_field, "")
