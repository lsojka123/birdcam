#!/usr/bin/env bash
set -euo pipefail

if [[ $EUID -ne 0 ]]; then
  echo "Uruchom: sudo bash install.sh"
  exit 1
fi

APP_DIR="/opt/birdcam"
USER_NAME="${SUDO_USER:-pi}"

apt update
apt install -y python3-picamera2 python3-opencv python3-flask ffmpeg

mkdir -p "$APP_DIR"
cp -r ./* "$APP_DIR/"
chown -R "$USER_NAME":"$USER_NAME" "$APP_DIR"
mkdir -p "/home/$USER_NAME/birdcam/videos"
chown -R "$USER_NAME":"$USER_NAME" "/home/$USER_NAME/birdcam"

sed "s|User=pi|User=$USER_NAME|; s|/home/pi|/home/$USER_NAME|g" \
  "$APP_DIR/systemd/birdcam.service" > /etc/systemd/system/birdcam.service

systemctl daemon-reload
systemctl enable birdcam.service
echo
echo "Instalacja zakończona."
echo "Uruchom: sudo systemctl start birdcam"
echo "Logi:    journalctl -u birdcam -f"
