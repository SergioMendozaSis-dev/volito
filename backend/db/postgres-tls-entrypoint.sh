#!/bin/sh
set -eu

public_dir=/var/lib/postgresql/tls-public
private_dir=/var/lib/postgresql/tls-private
certificate="$public_dir/server.crt"
private_key="$private_dir/server.key"

mkdir -p "$public_dir" "$private_dir"

if [ ! -s "$certificate" ] || [ ! -s "$private_key" ]; then
    openssl req -x509 -newkey rsa:3072 -sha256 -nodes \
        -keyout "$private_key" \
        -out "$certificate" \
        -days 1825 \
        -subj "/CN=postgres" \
        -addext "subjectAltName=DNS:postgres" \
        -addext "basicConstraints=critical,CA:TRUE" \
        -addext "keyUsage=critical,digitalSignature,keyEncipherment,keyCertSign,cRLSign" \
        -addext "extendedKeyUsage=serverAuth"
fi

chown postgres:postgres "$certificate" "$private_key"
chmod 0644 "$certificate"
chmod 0600 "$private_key"

exec /usr/local/bin/docker-entrypoint.sh "$@" \
    -c ssl=on \
    -c ssl_min_protocol_version=TLSv1.2 \
    -c ssl_cert_file="$certificate" \
    -c ssl_key_file="$private_key"
