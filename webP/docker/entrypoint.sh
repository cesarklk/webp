#!/usr/bin/env sh
set -e

cd /app

# If manage.py not present, initialize Django project
if [ ! -f "manage.py" ]; then
  echo "[entrypoint] Initializing Django project 'publicx'..."
  django-admin startproject publicx .

  # Patch settings.py for timezone, language, DB, DRF and Spectacular
  python - <<'PY'
import re, pathlib
p = pathlib.Path('publicx/settings.py')
s = p.read_text(encoding='utf-8')

s = re.sub(r"LANGUAGE_CODE = .*\n", "LANGUAGE_CODE = 'es-es'\n", s)
s = re.sub(r"TIME_ZONE = .*\n", "TIME_ZONE = 'Europe/Madrid'\n", s)

# Ensure USE_TZ present and True
if re.search(r"^USE_TZ = ", s, flags=re.M):
    s = re.sub(r"USE_TZ = .*\n", "USE_TZ = True\n", s)
else:
    s += "\nUSE_TZ = True\n"

# Add DRF & Spectacular to INSTALLED_APPS
s = re.sub(
    r"INSTALLED_APPS = \[[^\]]*\]",
    lambda m: m.group(0)[:-1] + ",\n    'rest_framework',\n    'drf_spectacular',\n]",
    s,
    flags=re.S,
)

# Replace DATABASES with env-based Postgres via decouple
s = re.sub(
    r"DATABASES = \{.*?\}\n",
    (
        "from decouple import config\n"
        "DATABASES = {\n"
        "    'default': {\n"
        "        'ENGINE': 'django.db.backends.postgresql',\n"
        "        'NAME': config('POSTGRES_DB', default='postgres'),\n"
        "        'USER': config('POSTGRES_USER', default='postgres'),\n"
        "        'PASSWORD': config('POSTGRES_PASSWORD', default='postgres'),\n"
        "        'HOST': config('POSTGRES_HOST', default='db'),\n"
        "        'PORT': config('POSTGRES_PORT', default='5432'),\n"
        "    }\n"
        "}\n"
    ),
    s,
    flags=re.S,
)

# Add Spectacular settings and REST_FRAMEWORK base
if 'SPECTACULAR_SETTINGS' not in s:
    s += (
        "\nREST_FRAMEWORK = {\n"
        "    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',\n"
        "}\n\n"
        "SPECTACULAR_SETTINGS = {\n"
        "    'TITLE': 'Publicx API',\n"
        "    'VERSION': '1.0.0',\n"
        "}\n"
    )

p.write_text(s, encoding='utf-8')
PY

  # Update urls.py to include schema and docs
  python - <<'PY'
from pathlib import Path
u = Path('publicx/urls.py')
s = u.read_text(encoding='utf-8')
if 'spectacular' not in s:
    s = s.replace(
        'from django.urls import path',
        'from django.urls import path\nfrom drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView',
    )
    s = s.replace(
        'urlpatterns = [',
        (
            'urlpatterns = [\n'
            '    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),\n'
            '    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),'
        ),
    )
    u.write_text(s, encoding='utf-8')
PY
fi

# Collect and migrate
python manage.py migrate --noinput

# Runserver
echo "[entrypoint] Starting Django dev server on 0.0.0.0:8000"
python manage.py runserver 0.0.0.0:8000
