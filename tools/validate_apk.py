#!/usr/bin/env python3
import argparse
import hashlib
import io
import json
import struct
import sys
import tarfile
import zipfile

REQUIRED_CONTROL = ("config.json", "icon.png", "description.txt", "changelog.txt", "start-stop.sh")
REQUIRED_DATA = ("./bin/headscale", "./scripts/start-stop-status", "./etc/config.yaml.default")


def norm_name(name):
    return name[2:] if name.startswith("./") else name


def png_size(data):
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("pas un PNG")
    if data[12:16] != b"IHDR":
        raise ValueError("pas d'IHDR")
    return struct.unpack(">II", data[16:24])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("apk")
    parser.add_argument("--package", default="headscale-native")
    parser.add_argument("--arch", default="x86-64")
    parser.add_argument("--version", required=True)
    parser.add_argument("--binary-sha256")
    args = parser.parse_args()

    errors = []
    with zipfile.ZipFile(args.apk) as z:
        names = set(z.namelist())
        for member in ("apkg-version", "control.tar.gz", "data.tar.gz"):
            if member not in names:
                errors.append(f"membre manquant dans le .apk: {member}")
        if errors:
            for e in errors:
                print(f"ERREUR: {e}", file=sys.stderr)
            sys.exit(1)
        if z.read("apkg-version").decode().strip() != "2.0":
            errors.append("apkg-version != 2.0")
        control = tarfile.open(fileobj=io.BytesIO(z.read("control.tar.gz")))
        data = tarfile.open(fileobj=io.BytesIO(z.read("data.tar.gz")))

    cmembers = {norm_name(m.name): m for m in control.getmembers()}
    for required in REQUIRED_CONTROL:
        if required not in cmembers:
            errors.append(f"CONTROL: fichier manquant: {required}")
    config = json.loads(control.extractfile(cmembers["config.json"]).read().decode("utf-8"))
    general = config.get("general", {})
    if general.get("package") != args.package:
        errors.append(f"general.package = {general.get('package')!r}, attendu {args.package!r}")
    if general.get("architecture") != args.arch:
        errors.append(f"general.architecture = {general.get('architecture')!r}, attendu {args.arch!r}")
    if general.get("version") != args.version:
        errors.append(f"general.version = {general.get('version')!r}, attendu {args.version!r}")
    for name, member in cmembers.items():
        if name.endswith(".sh") and not member.mode & 0o111:
            errors.append(f"CONTROL: {name} non exécutable (mode {oct(member.mode)})")
    icon = control.extractfile(cmembers["icon.png"]).read()
    w, h = png_size(icon)
    if (w, h) != (256, 256):
        errors.append(f"icon.png fait {w}x{h}, attendu 256x256")
    changelog = control.extractfile(cmembers["changelog.txt"]).read().decode("utf-8")
    if args.version not in changelog:
        errors.append(f"changelog.txt ne mentionne pas la version {args.version}")

    dmembers = {norm_name(m.name): m for m in data.getmembers()}
    for name in dmembers:
        if "CONTROL" in name.split("/"):
            errors.append(f"data.tar.gz ne doit pas contenir CONTROL: {name}")
    for required in REQUIRED_DATA:
        key = norm_name(required)
        if key not in dmembers:
            errors.append(f"data: fichier manquant: {required}")
    for required in ("bin/headscale", "scripts/start-stop-status"):
        if required in dmembers and not dmembers[required].mode & 0o111:
            errors.append(f"data: {required} non exécutable (mode {oct(dmembers[required].mode)})")
    if args.binary_sha256 and "bin/headscale" in dmembers:
        digest = hashlib.sha256(data.extractfile(dmembers["bin/headscale"]).read()).hexdigest()
        if digest != args.binary_sha256:
            errors.append(f"sha256 du binaire embarqué mismatch: {digest} != {args.binary_sha256}")
        else:
            print(f"  binaire embarqué: sha256 OK ({digest})")

    if errors:
        for e in errors:
            print(f"ERREUR: {e}", file=sys.stderr)
        sys.exit(1)
    print(f"OK: {args.apk}")
    print(f"  package={general.get('package')} version={general.get('version')} arch={general.get('architecture')}")
    print(f"  icon.png: {w}x{h}, control: {len(cmembers)} fichiers, data: {len(dmembers)} fichiers")


if __name__ == "__main__":
    main()
