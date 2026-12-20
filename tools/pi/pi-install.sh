#!/bin/bash
# Runs on the Pi (called by deploy.ps1): installs the custom fixtures and RGB scripts where QLC+ on Linux
# looks, fixes the I/O patch for Linux device names, sets up autostart and (re)starts QLC+.
set -e
SHOW=~/QLC4/Hidden-Workspace.qxw
mkdir -p ~/.qlcplus/fixtures ~/.qlcplus/rgbscripts ~/.config/autostart
cp ~/QLC4/_Fixtures/*.qxf ~/.qlcplus/fixtures/
cp ~/QLC4/_RGBScripts/*.js ~/.qlcplus/rgbscripts/
echo "Installed: $(ls ~/.qlcplus/fixtures | wc -l) fixtures, $(ls ~/.qlcplus/rgbscripts | wc -l) RGB scripts"

# Linux (ALSA / libftdi) names differ from Windows. QLC+ matches the UID first, so patch those.
sed -i \
  -e 's|<Input Plugin="MIDI" UID="APC mini mk2" Line="[0-9]*"|<Input Plugin="MIDI" UID="APC mini mk2 Control" Line="1"|' \
  -e 's|<Feedback Plugin="MIDI" UID="APC mini mk2" Line="[0-9]*"|<Feedback Plugin="MIDI" UID="APC mini mk2 Control" Line="1"|' \
  -e 's|UID="FT232R USB UART - DMX Output 1 - (S/N: \([A-Z0-9]*\))"|UID="FT232R USB UART (S/N: \1)"|' \
  "$SHOW"
grep -E '<(Input|Output|Feedback) Plugin="(MIDI|DMX USB)"' "$SHOW"

# Autostart in the desktop session: operate mode, web access on port 9999
cat > ~/.config/autostart/qlcplus.desktop <<DESK
[Desktop Entry]
Type=Application
Name=QLC+ show
Exec=qlcplus -o $SHOW -p -w
X-GNOME-Autostart-enabled=true
DESK

# Restart QLC+ in the running desktop session, if there is one
pkill -x qlcplus || true
sleep 2

# DMX USB: the Eurolite dongle (FT232R, S/N AU04BSFQ) must run as "Pro RX/TX" (type 0), as on the PC.
# QLC+ keeps this per machine in its settings, not in the show: QVariantMap {"AU04BSFQ": 0}.
CONF=~/.config/qlcplus/"Q Light Controller Plus.conf"
mkdir -p ~/.config/qlcplus; touch "$CONF"
if ! grep -q '^\[qlcftdi\]' "$CONF"; then
  cat >> "$CONF" <<'INI'

[qlcftdi]
typemap=@Variant(\0\0\0\b\0\0\0\x1\0\0\0\x10\0\x41\0U\0\x30\0\x34\0\x42\0S\0\x46\0Q\0\0\0\x2\0\0\0\0)
INI
fi
grep -A1 '^\[qlcftdi\]' "$CONF"
RT=/run/user/$(id -u)
if [ -S /tmp/.X11-unix/X0 ]; then       # the Debian QLC+ build has no Wayland plugin: use Xwayland (:0)
  XDG_RUNTIME_DIR=$RT DISPLAY=:0 setsid nohup qlcplus -o $SHOW -p -w > /tmp/qlcplus.log 2>&1 < /dev/null &
  sleep 8
  if pgrep -x qlcplus > /dev/null; then echo "QLC+ restarted in the desktop session"
  else echo "QLC+ did not start:"; tail -5 /tmp/qlcplus.log; fi
else
  echo "No desktop session found; QLC+ will start at the next boot"
fi
