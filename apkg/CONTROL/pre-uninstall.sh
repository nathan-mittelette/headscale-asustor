#!/bin/sh
APP_DIR="${APKG_PKG_DIR:-/usr/local/AppCentral/headscale-native}"
if [ -x "$APP_DIR/scripts/start-stop-status" ]; then
    "$APP_DIR/scripts/start-stop-status" stop >/dev/null 2>&1 || true
fi
exit 0
