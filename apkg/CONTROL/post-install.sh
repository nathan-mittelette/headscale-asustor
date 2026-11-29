#!/bin/sh
APP_DIR="${APKG_PKG_DIR:-/usr/local/AppCentral/headscale-native}"
DATA_DIR="${HEADSCALE_DATA_DIR:-/usr/local/AppData/headscale-native}"
BIN="$APP_DIR/bin/headscale"
CFG="$DATA_DIR/config.yaml"

mkdir -p "$DATA_DIR"
chmod 0755 "$BIN" "$APP_DIR/scripts/start-stop-status" 2>/dev/null || true

if [ ! -f "$CFG" ]; then
    cp "$APP_DIR/etc/config.yaml.default" "$CFG"
    NAS_IP="${AS_NAS_INET4_IP1:-}"
    if [ -n "$NAS_IP" ]; then
        sed -i "s|^server_url:.*|server_url: \"http://${NAS_IP}:8080\"|" "$CFG"
    fi
fi

if "$BIN" configtest -c "$CFG" >/dev/null 2>&1; then
    echo "Configuration valide: $CFG"
else
    echo "AVERTISSEMENT: configuration invalide: $CFG (voir: headscale configtest -c $CFG)" >&2
fi

exit 0
