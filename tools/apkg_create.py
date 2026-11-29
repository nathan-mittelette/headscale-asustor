#!/usr/bin/env python3
import argparse
import io
import json
import os
import sys
import tarfile
import tempfile
import zipfile

REQUIRED_GENERAL = ("package", "version", "architecture", "firmware")


def normalize(ti, mode=None):
    ti.uid = 0
    ti.gid = 0
    ti.uname = "root"
    ti.gname = "root"
    ti.mtime = 0
    if mode is not None:
        ti.mode = mode
    return ti


def control_filter(ti):
    if ti.isdir():
        return normalize(ti, mode=0o755)
    name = ti.name.rsplit("/", 1)[-1]
    mode = 0o755 if name.endswith((".sh", ".py")) else 0o644
    return normalize(ti, mode=mode)


def data_filter(ti):
    if "CONTROL" in ti.name.split("/"):
        return None
    return normalize(ti)


def create(app_dir, dest_dir):
    app_dir = os.path.abspath(app_dir)
    control_dir = os.path.join(app_dir, "CONTROL")
    config_file = os.path.join(control_dir, "config.json")
    if not os.path.isdir(control_dir):
        raise SystemExit(f"Dossier CONTROL introuvable: {control_dir}")
    if not os.path.isfile(config_file):
        raise SystemExit(f"config.json introuvable: {config_file}")
    with open(config_file, encoding="utf-8") as f:
        info = json.load(f)
    general = info.get("general", {})
    for field in REQUIRED_GENERAL:
        if not str(general.get(field, "")).strip():
            raise SystemExit(f"Champ general.{field} vide ou manquant dans config.json")
    package = general["package"]
    version = general["version"]
    arch = general["architecture"]
    os.makedirs(dest_dir, exist_ok=True)
    apk_path = os.path.join(dest_dir, f"{package}_{version}_{arch}.apk")
    with tempfile.TemporaryDirectory(prefix="apkg-") as tmp:
        control_tar = os.path.join(tmp, "control.tar.gz")
        data_tar = os.path.join(tmp, "data.tar.gz")
        with tarfile.open(control_tar, "w:gz") as tar:
            tar.add(control_dir, arcname=".", recursive=True, filter=control_filter)
        with tarfile.open(data_tar, "w:gz") as tar:
            tar.add(app_dir, arcname=".", recursive=True, filter=data_filter)
        with zipfile.ZipFile(apk_path, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("apkg-version", "2.0\n")
            z.write(control_tar, "control.tar.gz")
            z.write(data_tar, "data.tar.gz")
    return apk_path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("src")
    parser.add_argument("dest")
    args = parser.parse_args()
    print(create(args.src, args.dest))


if __name__ == "__main__":
    main()
