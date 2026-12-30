#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="/home/thomas/Workspaces/helloworld/strikers1945-godot"
BIN_SRC="$PROJECT_DIR/builds/linux/strikers1945-godot.x86_64"
ICON_SRC="$PROJECT_DIR/assets/icon.png"
DEB_STAGE="$PROJECT_DIR/builds/debian/pkg_root"
DEB_OUT="$PROJECT_DIR/builds/debian/strikers1945-godot_8.0.1_amd64.deb"

rm -rf "$DEB_STAGE"
mkdir -p "$DEB_STAGE/DEBIAN" \
         "$DEB_STAGE/usr/lib/strikers1945-godot" \
         "$DEB_STAGE/usr/bin" \
         "$DEB_STAGE/usr/share/applications" \
         "$DEB_STAGE/usr/share/icons/hicolor/256x256/apps"

cp "$BIN_SRC" "$DEB_STAGE/usr/lib/strikers1945-godot/strikers1945-godot.x86_64"
chmod 755 "$DEB_STAGE/usr/lib/strikers1945-godot/strikers1945-godot.x86_64"

cat > "$DEB_STAGE/usr/bin/strikers1945-godot" << 'EOF'
#!/usr/bin/env bash
exec /usr/lib/strikers1945-godot/strikers1945-godot.x86_64 "$@"
EOF
chmod 755 "$DEB_STAGE/usr/bin/strikers1945-godot"

cp "$ICON_SRC" "$DEB_STAGE/usr/share/icons/hicolor/256x256/apps/strikers1945-godot.png"

cat > "$DEB_STAGE/usr/share/applications/strikers1945-godot.desktop" << 'EOF'
[Desktop Entry]
Type=Application
Name=Strikers 1945 HD
Comment=Next-Gen 3D Cinematic 8-Stage Vertical Arcade Shooter (EN/ZH, Godot 4.3)
Exec=/usr/bin/strikers1945-godot
Icon=strikers1945-godot
Terminal=false
Categories=Game;ArcadeGame;
EOF

INSTALLED_KB=$(du -sk "$DEB_STAGE/usr" | awk '{print $1}')
cat > "$DEB_STAGE/DEBIAN/control" << EOF
Package: strikers1945-godot
Version: 8.0.1
Section: games
Priority: optional
Architecture: amd64
Installed-Size: ${INSTALLED_KB}
Depends: libc6 (>= 2.31), libgl1, libx11-6, libxcursor1, libxinerama1, libxrandr2, libxi6, libasound2t64 | libasound2
Maintainer: Strikers 1945 Godot Tribute <dev@localhost>
Description: Strikers 1945 HD Next-Gen Vertical Arcade Shooter (Godot 4.3)
 Next-gen 4x HD vertical arcade shoot-em-up featuring 8 stages with documentary
 3D world-landmark backdrops, 6 playable fighters with differentiated weapons,
 4-wingman charge attacks, authentic Stage 1-8 boss difficulty escalation across
 16 transforming sci-fi boss forms, full EN/ZH bilingual UI, and 11 stereo BGM tracks.
EOF

chmod 0755 "$DEB_STAGE/DEBIAN"
chmod 0644 "$DEB_STAGE/DEBIAN/control"
dpkg-deb --root-owner-group --build "$DEB_STAGE" "$DEB_OUT"
rm -rf "$DEB_STAGE"
ls -lh "$DEB_OUT"
dpkg-deb --info "$DEB_OUT"
