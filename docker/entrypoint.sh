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

TLS_DIR="/etc/apache2/ssl"
TLS_CERT="$TLS_DIR/server.crt"
TLS_KEY="$TLS_DIR/server.key"
TLS_ENABLED=0

mkdir -p "$TLS_DIR"

if [ -s "$TLS_CERT" ] && [ -s "$TLS_KEY" ]; then
    TLS_ENABLED=1
elif [ "${TLS_SELF_SIGNED:-true}" = "true" ]; then
    openssl req -x509 -nodes -newkey rsa:2048 -days 825 \
        -keyout "$TLS_KEY" -out "$TLS_CERT" \
        -subj "/CN=localhost" \
        -addext "subjectAltName=DNS:localhost,IP:127.0.0.1" \
        -addext "basicConstraints=critical,CA:FALSE" \
        -addext "keyUsage=critical,digitalSignature,keyEncipherment" \
        -addext "extendedKeyUsage=serverAuth" >/dev/null 2>&1
    chmod 600 "$TLS_KEY"
    TLS_ENABLED=1
fi

if [ "$TLS_ENABLED" = "1" ]; then
    a2enmod ssl >/dev/null
    a2ensite it-class-ssl >/dev/null
    if [ "${HTTPS_REDIRECT:-true}" = "true" ]; then
        a2enmod rewrite >/dev/null
        HTTPS_PUBLIC_PORT="${HTTPS_PUBLIC_PORT:-8443}"
        if [ "$HTTPS_PUBLIC_PORT" = "443" ]; then
            TARGET="https://%1%{REQUEST_URI}"
        else
            TARGET="https://%1:${HTTPS_PUBLIC_PORT}%{REQUEST_URI}"
        fi
        cat > /etc/apache2/it-class-redirect.conf <<EOF
RewriteEngine On
RewriteCond %{HTTPS} off
RewriteCond %{HTTP_HOST} ^(\\[[^\\]]+\\]|[^:]+)
RewriteRule ^ ${TARGET} [R=301,L]
EOF
    fi
else
    echo "TLS is disabled: no certificate at $TLS_CERT and TLS_SELF_SIGNED is not true." >&2
fi

exec "$@"
