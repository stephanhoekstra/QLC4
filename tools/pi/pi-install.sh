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
  "$SHOW"
# DMX out: QLC+'s DMX USB plugin can't drive the dongle on Linux, so QLC+ sends E1.31 to 127.0.0.1:5569
# and the qlc-dmx-bridge service (e131dmx.py) forwards it to /dev/ttyUSB0 in the Enttec Pro protocol.
python3 - "$SHOW" <<'PY'
import re, sys
p = sys.argv[1]; s = open(p).read()
s = re.sub(r'<Output Plugin="DMX USB"[^>]*>\s*<PluginParameters UniverseChannels="(\d+)"\s*/>',
           r'<Output Plugin="E1.31" UID="127.0.0.1" Line="0">\n     <PluginParameters UniverseChannels="\1" '
           r'multicast="0" ucastIP="127.0.0.1" ucastPort="5569" universe="1"/>', s)
open(p, "w").write(s)
PY
grep -E -A1 '<(Input|Output|Feedback) Plugin="(MIDI|DMX USB|E1.31)"' "$SHOW"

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

# Give the dongle back to the kernel serial driver (an older QLC+ setup may have detached it via libftdi)
if [ ! -e /dev/ttyUSB0 ]; then
  for d in /sys/bus/usb/devices/*; do
    if [ "$(cat $d/idVendor 2>/dev/null)" = 0403 ] && [ "$(cat $d/idProduct 2>/dev/null)" = 6001 ]; then
      echo "$(basename $d):1.0" | sudo tee /sys/bus/usb/drivers/ftdi_sio/bind > /dev/null || true
    fi
  done
  sleep 1
fi
sudo cp ~/QLC4/tools/pi/qlc-dmx-bridge.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable qlc-dmx-bridge >/dev/null 2>&1
sudo systemctl restart qlc-dmx-bridge
sleep 2; systemctl is-active qlc-dmx-bridge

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
