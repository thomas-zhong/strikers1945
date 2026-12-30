#!/usr/bin/env python3
"""Ensure Godot 4.3 editor_settings-4.tres points to our local Android SDK, OpenJDK 17, and debug.keystore."""
import os
import re

cfg_dir = "/home/thomas/.config/godot"
os.makedirs(cfg_dir, exist_ok=True)
cfg_path = os.path.join(cfg_dir, "editor_settings-4.3.tres")

java_home = "/usr/lib/jvm/java-17-openjdk-amd64"
if not os.path.isdir(java_home):
    for d in sorted(os.listdir("/usr/lib/jvm")):
        if "java-17" in d or "java-21" in d:
            java_home = os.path.join("/usr/lib/jvm", d)
            break

entries = {
    'export/android/android_sdk_path': '"/home/thomas/Android/Sdk"',
    'export/android/java_sdk_path': f'"{java_home}"',
    'export/android/debug_keystore': '"/home/thomas/.android/debug.keystore"',
    'export/android/debug_keystore_user': '"androiddebugkey"',
    'export/android/debug_keystore_pass': '"android"',
}

if os.path.exists(cfg_path):
    with open(cfg_path, "r", encoding="utf-8") as f:
        text = f.read()
else:
    text = '[gd_resource type="EditorSettings" format=3]\n\n[resource]\n'

if "[resource]" not in text:
    text += "\n[resource]\n"

for k, v in entries.items():
    pat = re.compile(rf'^{re.escape(k)}\s*=.*$', re.MULTILINE)
    line = f"{k} = {v}"
    if pat.search(text):
        text = pat.sub(line, text)
    else:
        text = text.rstrip() + "\n" + line + "\n"

with open(cfg_path, "w", encoding="utf-8") as f:
    f.write(text)
print(f"Updated {cfg_path} (java_sdk_path={java_home})")
