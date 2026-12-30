FROM python:3.11-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONUTF8=1 \
    PIP_NO_CACHE_DIR=1

RUN apt-get update && apt-get install -y --no-install-recommends \
        apache2 \
        apache2-dev \
        apache2-utils \
        bash \
        build-essential \
        openssl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt mod_wsgi==6.1.2 \
    && mod_wsgi-express install-module > /tmp/wsgi-module.txt \
    && { grep '^LoadModule' /tmp/wsgi-module.txt || echo 'LoadModule wsgi_module /usr/lib/apache2/modules/mod_wsgi.so'; } > /etc/apache2/mods-available/wsgi.load \
    && rm /tmp/wsgi-module.txt \
    && a2enmod wsgi

COPY docker/apache.conf /etc/apache2/sites-available/it-class.conf
COPY docker/apache-ssl.conf /etc/apache2/sites-available/it-class-ssl.conf
COPY docker/wsgi.conf /etc/apache2/conf-available/it-class-wsgi.conf
RUN echo "ServerName localhost" > /etc/apache2/conf-available/servername.conf \
    && a2enconf servername \
    && a2enconf it-class-wsgi \
    && a2dissite 000-default.conf \
    && a2ensite it-class.conf

COPY docker/entrypoint.sh /usr/local/bin/entrypoint.sh
COPY docker/healthcheck.py /usr/local/bin/healthcheck.py
RUN chmod +x /usr/local/bin/entrypoint.sh

COPY . .

EXPOSE 80 443

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python /usr/local/bin/healthcheck.py || exit 1

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
CMD ["apachectl", "-D", "FOREGROUND"]
