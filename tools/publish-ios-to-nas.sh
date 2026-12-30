#!/bin/bash
set -e
SRC="$HOME/Workspaces/helloworld/strikers1945-godot/builds/ios"
DST="$HOME/nas/source_code/strikers1945-ios-builds"
mkdir -p "$DST"
cp -v "$SRC"/*.zip "$DST"/
echo "已发布到 $DST"
ls -lh "$DST"
