## Define environment variables for web
Create `.env` file by the following table.

| Name | Detail | Example |
| :---- | :---- | :---- |
| `GUNICORN_BIND` | Socket address Gunicorn listens on | `0.0.0.0:8080` |
| `GUNICORN_CHDIR` | Working directory switched to before loading the WSGI app | `/opt/app` |
| `GUNICORN_WSGI_APP` | WSGI entry point (`module:callable`) | `config.wsgi:application` |
| `GUNICORN_WORKERS` | Number of worker processes (defaults to `1` in `development`, `2` otherwise) | `2` |
| `GUNICORN_WORKER_CLASS` | Gunicorn worker class | `gthread` |
| `GUNICORN_THREADS` | Threads per worker (defaults to `1` in `development`, `2` otherwise) | `2` |
| `GUNICORN_RELOAD` | Auto-reload on code changes (`true`/`false`, defaults to `true` in `development`) | `false` |
| `GUNICORN_TIMEOUT` | Worker request timeout in seconds (keep at or above Nginx `proxy_read_timeout`) | `90` |
| `GUNICORN_GRACEFUL_TIMEOUT` | Graceful shutdown/reload timeout in seconds | `30` |
| `GUNICORN_KEEPALIVE` | Keep-alive wait time in seconds for upstream reuse | `5` |
| `GUNICORN_LOGLEVEL` | Gunicorn error log level (`debug` in `development`, `info` otherwise) | `info` |
| `DJANGO_EXECUTABLE_TYPE`             | Runtime mode selector (`development` or `release`) controlling debug/security defaults | development |
| `DJANGO_WWW_VHOST`                   | Comma-separated hostnames allowed in `ALLOWED_HOSTS` behind the proxy | localhost,127.0.0.1,www.localnet.internal |
| `DJANGO_TRUSTED_ORIGINS`             | Comma-separated scheme+host origins for Django CSRF verification | `http://localhost,http://127.0.0.1,http://www.localnet.internal` |
| `DJANGO_SECRET_KEY`                  | Cryptographic key for Django signing, sessions, and CSRF tokens | django-insecure-key |
| `DJANGO_LANGUAGE_CODE`               | Default UI/locale language code (`LANGUAGE_CODE`) | en, ja, etc. |
| `DJANGO_AUTH_LDAP_SERVER_URI`        | LDAP/LDAPS endpoint URI (`ldaps://` recommended for port 636) | `ldaps://hogehoge.local.ad:636` |
| `DJANGO_AUTH_LDAP_BIND_DN`           | Distinguished Name of the service account used for LDAP searches | CN=ldap-bind-account,OU=BindAccounts,DC=hogehoge,DC=local,DC=ad |
| `DJANGO_AUTH_LDAP_BIND_PASSWORD`     | Password for `AUTH_LDAP_BIND_DN` (store in secret/env, not git) | BindPassword |
| `DJANGO_AUTH_LDAP_START_TLS`         | Enable StartTLS on LDAP connections (false when using `ldaps://` on 636) | false |
| `DJANGO_AUTH_LDAP_USER_SEARCH_BASE`  | Base DN scope for searching AD user entries | DC=hogehoge,DC=local,DC=ad |
| `DJANGO_AUTH_LDAP_GROUP_SEARCH_BASE` | Base DN scope for searching AD security groups | DC=hogehoge,DC=local,DC=ad |
| `DJANGO_AUTH_LDAP_REQUIRE_GROUPS`    | Groups DN required for login (empty denies all logins) | CN=allowed-group1,OU=AllowedGroups,DC=hogehoge,DC=local,DC=ad;CN=allowed-group2,OU=AllowedGroups,DC=hogehoge,DC=local,DC=ad |
| `DJANGO_AUTH_LDAP_STAFF_GROUP`       | Group DN mapped to Django `is_staff` permission | CN=ldap-staff-account,OU=Groups,DC=hogehoge,DC=local,DC=ad |
| `DJANGO_AUTH_LDAP_SUPERUSER_GROUP`   | Group DN mapped to Django `is_superuser` permission | CN=ldap-superuser-account,OU=Groups,DC=hogehoge,DC=local,DC=ad |

Please see [env.sample](./env.sample) for details if needed.