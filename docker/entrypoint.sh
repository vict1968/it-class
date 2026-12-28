#!/bin/sh
set -eu

HTPASSWD_FILE="/etc/apache2/.htpasswd"

if [ -n "${BASIC_AUTH_USER:-}" ] && [ -n "${BASIC_AUTH_PASSWORD:-}" ]; then
    htpasswd -bcB "$HTPASSWD_FILE" "$BASIC_AUTH_USER" "$BASIC_AUTH_PASSWORD" >/dev/null
fi

if [ ! -s "$HTPASSWD_FILE" ]; then
    echo "htpasswd file $HTPASSWD_FILE is missing or empty." >&2
    echo "Set BASIC_AUTH_USER and BASIC_AUTH_PASSWORD environment variables." >&2
    exit 1
fi

chown root:www-data "$HTPASSWD_FILE"
chmod 640 "$HTPASSWD_FILE"

exec "$@"
