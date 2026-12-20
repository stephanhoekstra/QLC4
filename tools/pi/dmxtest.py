#!/usr/bin/env python3
"""Send DMX straight to the Eurolite/Enttec-Pro style dongle via the Linux ftdi_sio driver, bypassing QLC+.
Usage: python3 dmxtest.py [pro|open] ch=val ...   e.g. python3 dmxtest.py pro 141=255 142=255
Stop QLC+ first (pkill -x qlcplus) and make sure /dev/ttyUSB0 exists."""
import os, sys, time, termios, fcntl, array

mode = sys.argv[1] if len(sys.argv) > 1 else "pro"
vals = dict(map(int, a.split("=")) for a in sys.argv[2:]) or {141: 255, 142: 255}
frame = bytearray(512)
for ch, v in vals.items():
    frame[ch - 1] = v

fd = os.open("/dev/ttyUSB0", os.O_RDWR | os.O_NOCTTY)
attr = termios.tcgetattr(fd)
attr[0] = attr[1] = attr[3] = 0
attr[2] = termios.CS8 | termios.CSTOPB | termios.CLOCAL | termios.CREAD   # 8N2
speed = termios.B57600 if mode == "pro" else termios.B38400
attr[4] = attr[5] = speed
termios.tcsetattr(fd, termios.TCSANOW, attr)
if mode == "open":                     # 250 kbaud via custom divisor: 38400 alias -> 250000 (setserial trick)
    import struct
    TIOCGSERIAL, TIOCSSERIAL, ASYNC_SPD_CUST = 0x541E, 0x541F, 0x0030
    buf = array.array("i", [0] * 32)
    fcntl.ioctl(fd, TIOCGSERIAL, buf)
    buf[4] = (buf[4] & ~0x1030) | ASYNC_SPD_CUST   # flags
    buf[6] = buf[7] // 250000 if buf[7] else 96    # custom_divisor = baud_base / 250000
    fcntl.ioctl(fd, TIOCSSERIAL, buf)

end = time.time() + 20
n = 0
while time.time() < end:
    if mode == "pro":
        data = b"\x00" + bytes(frame)                      # start code + 512 channels
        os.write(fd, b"\x7e\x06" + len(data).to_bytes(2, "little") + data + b"\xe7")
    else:
        fcntl.ioctl(fd, 0x5427)                            # TIOCSBRK
        time.sleep(0.0002)
        fcntl.ioctl(fd, 0x5428)                            # TIOCCBRK
        os.write(fd, b"\x00" + bytes(frame))
    n += 1
    time.sleep(0.03)
print(f"sent {n} {mode} frames with {vals}")
