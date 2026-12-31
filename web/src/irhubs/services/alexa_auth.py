import base64
from datetime import datetime, timezone
import hmac
import hashlib
import logging
import posixpath
from urllib.parse import urlparse

from cryptography import x509
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.x509.oid import ExtensionOID
from django.conf import settings
from django.core.cache import cache
import requests

logger = logging.getLogger(__name__)

TIMESTAMP_TOLERANCE_SECONDS = 150
CERT_CACHE_TTL_SECONDS = 60 * 60


class AlexaAuthError(Exception):
  def __init__(self, message: str, *, status_code: int = 401):
    super().__init__(message)
    self.status_code = status_code


def extract_application_id(payload: dict) -> str | None:
  session_app = ((payload.get("session") or {}).get("application") or {}).get("applicationId")
  if isinstance(session_app, str) and session_app.strip():
    return session_app.strip()

  context_app = (
    ((payload.get("context") or {}).get("System") or {}).get("application") or {}
  ).get("applicationId")
  if isinstance(context_app, str) and context_app.strip():
    return context_app.strip()

  return None


def verify_skill_id(payload: dict) -> None:
  expected_skill_id = (getattr(settings, "ALEXA_IRC_SKILL_ID", "") or "").strip()
  if not expected_skill_id:
    logger.error("ALEXA_IRC_SKILL_ID is not configured; rejecting Alexa webhook.")
    raise AlexaAuthError("skill id not configured", status_code=403)

  actual_skill_id = extract_application_id(payload)
  if not actual_skill_id or not hmac.compare_digest(actual_skill_id, expected_skill_id):
    logger.warning(
      "Rejected Alexa IR webhook due to skill ID mismatch: received=%s",
      actual_skill_id,
    )
    raise AlexaAuthError("invalid skill id", status_code=403)


def verify_timestamp(payload: dict, tolerance_seconds: int = TIMESTAMP_TOLERANCE_SECONDS) -> None:
  req = payload.get("request") or {}
  request_type = req.get("type")
  ts_raw = req.get("timestamp")
  if not isinstance(ts_raw, str) or not ts_raw.strip():
    logger.warning("Alexa timestamp missing: request_type=%s", request_type)
    raise AlexaAuthError("missing timestamp", status_code=401)

  try:
    ts = datetime.fromisoformat(ts_raw.replace("Z", "+00:00"))
  except ValueError as exc:
    logger.warning(
      "Alexa timestamp parse failed: request_type=%s raw=%s",
      request_type,
      ts_raw,
    )
    raise AlexaAuthError("invalid timestamp", status_code=401) from exc

  if ts.tzinfo is None:
    ts = ts.replace(tzinfo=timezone.utc)

  now = datetime.now(timezone.utc)
  delta = abs((now - ts).total_seconds())
  if delta > tolerance_seconds:
    logger.warning(
      "Alexa timestamp out of range: request_type=%s delta_sec=%.1f tolerance_sec=%d ts=%s now=%s",
      request_type,
      delta,
      tolerance_seconds,
      ts.isoformat(),
      now.isoformat(),
    )
    raise AlexaAuthError("timestamp out of range", status_code=401)


def _validate_cert_url(cert_url: str) -> None:
  if not cert_url:
    logger.warning("Alexa SignatureCertChainUrl header is missing.")
    raise AlexaAuthError("missing cert url", status_code=401)

  parsed = urlparse(cert_url)
  scheme = parsed.scheme.lower()
  host = (parsed.hostname or "").lower()
  normalized_path = posixpath.normpath(parsed.path or "")

  if scheme != "https":
    logger.warning("Alexa cert URL invalid scheme: scheme=%s url=%s", scheme, cert_url)
    raise AlexaAuthError("invalid cert scheme", status_code=401)
  if host != "s3.amazonaws.com":
    logger.warning("Alexa cert URL invalid host: host=%s url=%s", host, cert_url)
    raise AlexaAuthError("invalid cert host", status_code=401)
  if parsed.port not in (None, 443):
    logger.warning("Alexa cert URL invalid port: port=%s url=%s", parsed.port, cert_url)
    raise AlexaAuthError("invalid cert port", status_code=401)
  if not normalized_path.startswith("/echo.api/"):
    logger.warning("Alexa cert URL invalid path: path=%s url=%s", normalized_path, cert_url)
    raise AlexaAuthError("invalid cert path", status_code=401)


def _fetch_cert_pem(cert_url: str) -> bytes:
  cache_key = f"alexa_cert:{cert_url}"
  cached = cache.get(cache_key)
  if cached is not None:
    logger.debug("Alexa cert cache hit: url=%s", cert_url)
    return cached

  try:
    resp = requests.get(cert_url, timeout=5)
    resp.raise_for_status()
  except requests.RequestException as exc:
    logger.error(
      "Failed to fetch Alexa signing cert: url=%s error=%s",
      cert_url,
      exc,
    )
    raise AlexaAuthError("failed to fetch cert", status_code=401) from exc

  cache.set(cache_key, resp.content, timeout=CERT_CACHE_TTL_SECONDS)
  logger.info("Fetched and cached Alexa signing cert: url=%s", cert_url)
  return resp.content


def verify_signature(request, body: bytes | None = None) -> None:
  target_body = request.body if body is None else body
  cert_url = request.META.get("HTTP_SIGNATURECERTCHAINURL", "")
  sig256_b64 = request.META.get("HTTP_SIGNATURE_256", "")
  sig_b64 = request.META.get("HTTP_SIGNATURE", "")

  if sig256_b64:
    active_sig_b64 = sig256_b64
    hash_alg = hashes.SHA256()
    sig_header_name = "Signature-256"
  elif sig_b64:
    active_sig_b64 = sig_b64
    hash_alg = hashes.SHA1()
    sig_header_name = "Signature"
  else:
    logger.warning(
      "Alexa Signature header missing: cert_url_present=%s remote_addr=%s",
      bool(cert_url),
      request.META.get("REMOTE_ADDR"),
    )
    raise AlexaAuthError("missing signature", status_code=401)

  _validate_cert_url(cert_url)

  try:
    signature = base64.b64decode(active_sig_b64, validate=True)
  except Exception as exc:
    logger.warning(
      "Alexa %s base64 decode failed: cert_url=%s error=%s",
      sig_header_name,
      cert_url,
      exc,
    )
    raise AlexaAuthError("invalid signature encoding", status_code=401) from exc

  try:
    cert = x509.load_pem_x509_certificate(_fetch_cert_pem(cert_url))
  except AlexaAuthError:
    raise
  except Exception as exc:
    logger.error(
      "Failed to parse Alexa X.509 certificate: cert_url=%s error=%s",
      cert_url,
      exc,
    )
    raise AlexaAuthError("invalid certificate", status_code=401) from exc

  now = datetime.now(timezone.utc)
  if now < cert.not_valid_before_utc or now > cert.not_valid_after_utc:
    logger.warning(
      "Alexa certificate outside validity period: cert_url=%s not_before=%s not_after=%s now=%s",
      cert_url,
      cert.not_valid_before_utc.isoformat(),
      cert.not_valid_after_utc.isoformat(),
      now.isoformat(),
    )
    raise AlexaAuthError("certificate expired", status_code=401)

  try:
    san = cert.extensions.get_extension_for_oid(ExtensionOID.SUBJECT_ALTERNATIVE_NAME).value
    dns_names = san.get_values_for_type(x509.DNSName)
  except x509.ExtensionNotFound as exc:
    logger.warning("Alexa certificate missing SAN extension: cert_url=%s", cert_url)
    raise AlexaAuthError("missing SAN", status_code=401) from exc

  if "echo-api.amazon.com" not in dns_names:
    logger.warning(
      "Alexa certificate SAN mismatch: cert_url=%s dns_names=%s",
      cert_url,
      dns_names,
    )
    raise AlexaAuthError("SAN mismatch", status_code=401)

  try:
    cert.public_key().verify(signature, target_body, padding.PKCS1v15(), hash_alg)
  except Exception as exc:
    content_length = (
      request.META.get("CONTENT_LENGTH")
      or request.META.get("HTTP_CONTENT_LENGTH")
    )
    logger.warning(
      "Alexa signature verification failed: header=%s alg=%s cert_url=%s "
      "body_len=%d content_length=%s sig_b64_len=%d sig_len=%d error=%s",
      sig_header_name,
      hash_alg.name,
      cert_url,
      len(target_body),
      content_length,
      len(active_sig_b64),
      len(signature),
      exc,
    )
    raise AlexaAuthError("signature mismatch", status_code=401) from exc


def authenticate_alexa_request(
  request,
  payload: dict,
  *,
  raw_body: bytes | None = None,
) -> None:
  verify_skill_id(payload)
  verify_timestamp(payload)
  verify_signature_enabled = getattr(settings, "ALEXA_VERIFY_SIGNATURE", True)
  if verify_signature_enabled:
    verify_signature(request, body=raw_body)
  else:
    logger.warning("ALEXA_VERIFY_SIGNATURE is disabled; skipping signature verification.")
