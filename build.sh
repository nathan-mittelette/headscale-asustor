#!/usr/bin/env bash
set -euo pipefail

UPSTREAM_REPO="juanfont/headscale"
PKG_ID="headscale-native"
ASSET_ARCH="linux_amd64"

if [ $# -lt 1 ]; then
    echo "Usage: $0 <version-upstream>   ex: $0 0.29.8" >&2
    exit 2
fi

VERSION="$1"
if ! printf '%s' "$VERSION" | grep -Eq '^[0-9]+\.[0-9]+\.[0-9]+$'; then
    echo "Version invalide (semver strict requis, ex: 0.29.8): $VERSION" >&2
    exit 2
fi
PKG_VERSION="${VERSION}.r1"
ASSET_NAME="headscale_${VERSION}_${ASSET_ARCH}"

ROOT="$(cd "$(dirname "$0")" && pwd)"
BUILD="$ROOT/build"
DIST="$ROOT/dist"
STAGE="$BUILD/apkg-src"

mkdir -p "$BUILD" "$DIST"

echo "==> Vérification du tag upstream v${VERSION}"
check_tag() {
    if command -v gh >/dev/null 2>&1; then
        out="$(gh api "repos/${UPSTREAM_REPO}/git/ref/tags/v${VERSION}" 2>&1)" && return 0
        if printf '%s' "$out" | grep -qi 'rate limit'; then
            echo "    gh est rate-limité, nouvelle tentative dans 60 s"
            sleep 60
            gh api "repos/${UPSTREAM_REPO}/git/ref/tags/v${VERSION}" >/dev/null 2>&1 && return 0
        fi
        return 1
    fi
    code="$(curl -s -o /dev/null -w '%{http_code}' -I "https://github.com/${UPSTREAM_REPO}/releases/tag/v${VERSION}")"
    [ "$code" = "200" ]
}
check_tag || { echo "Tag v${VERSION} introuvable sur ${UPSTREAM_REPO}" >&2; exit 1; }

echo "==> Téléchargement de ${ASSET_NAME} et checksums.txt"
if [ -f "$BUILD/$ASSET_NAME" ] && [ -f "$BUILD/checksums.txt" ]; then
    echo "    artefacts déjà présents dans build/, téléchargement ignoré"
else
    if command -v gh >/dev/null 2>&1; then
        gh release download "v${VERSION}" --repo "$UPSTREAM_REPO" --dir "$BUILD" --pattern 'checksums.txt'
        gh release download "v${VERSION}" --repo "$UPSTREAM_REPO" --dir "$BUILD" \
            --pattern "$ASSET_NAME" --pattern "${ASSET_NAME}.tar.gz" || true
    else
        base="https://github.com/${UPSTREAM_REPO}/releases/download/v${VERSION}"
        curl -fsSL "$base/checksums.txt" -o "$BUILD/checksums.txt"
        curl -fsSL "$base/$ASSET_NAME" -o "$BUILD/$ASSET_NAME" \
            || curl -fsSL "$base/${ASSET_NAME}.tar.gz" -o "$BUILD/${ASSET_NAME}.tar.gz"
    fi
fi

if [ -f "$BUILD/${ASSET_NAME}.tar.gz" ] && [ ! -f "$BUILD/$ASSET_NAME" ]; then
    echo "==> Extraction de ${ASSET_NAME}.tar.gz"
    tar -xzf "$BUILD/${ASSET_NAME}.tar.gz" -C "$BUILD"
fi
[ -f "$BUILD/$ASSET_NAME" ] || { echo "Asset ${ASSET_NAME} introuvable dans la release v${VERSION}" >&2; exit 1; }

echo "==> Vérification sha256 contre checksums.txt upstream"
EXPECTED="$(awk -v f="$ASSET_NAME" '$2 == f {print $1}' "$BUILD/checksums.txt")"
[ -n "$EXPECTED" ] || { echo "Pas d'entrée sha256 pour ${ASSET_NAME} dans checksums.txt" >&2; exit 1; }
ACTUAL="$(sha256sum "$BUILD/$ASSET_NAME" | awk '{print $1}')"
if [ "$EXPECTED" != "$ACTUAL" ]; then
    echo "sha256 mismatch: attendu $EXPECTED, obtenu $ACTUAL" >&2
    exit 1
fi
echo "    sha256 OK: $ACTUAL"

echo "==> Vérification du binaire"
chmod +x "$BUILD/$ASSET_NAME"
"$BUILD/$ASSET_NAME" version
"$BUILD/$ASSET_NAME" version | grep -q "v${VERSION}" \
    || { echo "Le binaire ne rapporte pas la version v${VERSION}" >&2; exit 1; }

echo "==> Préparation de l'arborescence du package (version ${PKG_VERSION})"
rm -rf "$STAGE"
cp -a "$ROOT/apkg" "$STAGE"
install -m 0755 "$BUILD/$ASSET_NAME" "$STAGE/bin/headscale"
jq --arg v "$PKG_VERSION" '.general.version = $v' "$ROOT/apkg/CONTROL/config.json" > "$STAGE/CONTROL/config.json"
sed -e "s/@PKG_VERSION@/${PKG_VERSION}/g" -e "s/@VERSION@/${VERSION}/g" \
    "$ROOT/apkg/CONTROL/changelog.txt" > "$STAGE/CONTROL/changelog.txt"
if command -v curl >/dev/null 2>&1; then
    curl -fsSL "https://raw.githubusercontent.com/${UPSTREAM_REPO}/v${VERSION}/config-example.yaml" \
        -o "$STAGE/etc/config-example-upstream.yaml" \
        || echo "    (config-example.yaml upstream non téléchargé, ignoré)"
fi
chmod 0755 "$STAGE/CONTROL/"*.sh "$STAGE/scripts/start-stop-status"

echo "==> Packaging APKG 2.0"
python3 "$ROOT/tools/apkg_create.py" "$STAGE" "$DIST"

APK="$DIST/${PKG_ID}_${PKG_VERSION}_x86-64.apk"
echo "==> Validation de $APK"
python3 "$ROOT/tools/validate_apk.py" "$APK" --version "$PKG_VERSION" --binary-sha256 "$ACTUAL"

echo
echo "==> OK: $APK"
sha256sum "$APK"
