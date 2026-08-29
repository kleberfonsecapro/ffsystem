#!/bin/bash
set -e
set -o pipefail

cleanup() {
    echo "Recebido sinal de parada. Encerrando servidor..."
    kill -TERM "$gunicorn_pid" 2>/dev/null || true
    wait "$gunicorn_pid" 2>/dev/null || true
    exit 0
}
trap cleanup SIGTERM SIGINT

# Rejeita senhas de superuser frágeis (bloqueio de bootstrap com senha padrão).
WEAK_PASSWORDS="admin admin123 password password123 123456 12345678 123456789 qwerty senha letmein 111111 abc123"
is_weak_password() {
    local pwd="$1"
    [ ${#pwd} -lt 12 ] && return 0
    [ -z "$(printf '%s' "$pwd" | tr -d '0-9')" ] && return 0
    local w
    for w in $WEAK_PASSWORDS; do
        [ "$pwd" = "$w" ] && return 0
    done
    return 1
}

python manage.py migrate --noinput
python manage.py collectstatic --noinput
python manage.py createcachetable --database default cache_table_groq 2>/dev/null || true

if [ -n "$DJANGO_SUPERUSER_USERNAME" ] && [ -n "$DJANGO_SUPERUSER_PASSWORD" ]; then
  if is_weak_password "$DJANGO_SUPERUSER_PASSWORD"; then
    echo "ERRO: DJANGO_SUPERUSER_PASSWORD é fraca. Defina uma senha com pelo menos 12 caracteres, sem ser numérica pura nem conhecida. Abortando." >&2
    exit 1
  fi
  python manage.py shell -c "
import os
from django.contrib.auth.models import User

username = os.environ.get('DJANGO_SUPERUSER_USERNAME', 'admin')
email = os.environ.get('DJANGO_SUPERUSER_EMAIL', 'admin@example.com')
password = os.environ.get('DJANGO_SUPERUSER_PASSWORD', '')

try:
    user = User.objects.get(username=username)
    user.set_password(password)
    user.email = email
    user.save()
    print(f'Superuser \"{username}\" atualizado.')
except User.DoesNotExist:
    User.objects.create_superuser(username, email, password)
    print(f'Superuser \"{username}\" criado.')
" 2>&1 || true
fi

WORKERS=${GUNICORN_WORKERS:-$(nproc 2>/dev/null || echo 1)}
WORKERS=$((WORKERS * 2 + 1))

gunicorn core.wsgi:application \
    --bind 0.0.0.0:"${GUNICORN_PORT:-8000}" \
    --workers "$WORKERS" \
    --timeout 120 &
gunicorn_pid=$!
wait "$gunicorn_pid"
