#!/usr/bin/env python3
"""Send DMX straight to the dongle via the Linux ftdi_sio driver (/dev/ttyUSB0), bypassing QLC+.
Usage: python3 dmxtest.py MODE [BAUD] ch=val ...
  MODE pro : Enttec Pro packets (0x7E 6 len ... 0xE7), what QLC+ calls "Pro RX/TX"
  MODE open: raw DMX (break + start code + 512 slots), what QLC+ calls "Open TX"; BAUD should be 250000
  e.g. python3 dmxtest.py pro 250000 141=255 142=255
Stop QLC+ first (pkill -x qlcplus) and make sure /dev/ttyUSB0 exists."""
import array, fcntl, os, struct, sys, time

mode = sys.argv[1]
args = sys.argv[2:]
baud = int(args.pop(0)) if args and "=" not in args[0] else 250000
vals = dict(map(int, a.split("=")) for a in args) or {141: 255, 142: 255}
frame = bytearray(512)
for ch, v in vals.items():
    frame[ch - 1] = v

fd = os.open("/dev/ttyUSB0", os.O_RDWR | os.O_NOCTTY)
# termios2 with BOTHER for an arbitrary baud rate, 8N2, raw
TCGETS2, TCSETS2 = 0x802C542A, 0x402C542B
BOTHER, CBAUD, CS8, CSTOPB, CREAD, CLOCAL = 0o010000, 0o010017, 0o60, 0o100, 0o200, 0o4000
buf = bytearray(44)
fcntl.ioctl(fd, TCGETS2, buf)
iflag, oflag, cflag, lflag = struct.unpack_from("4I", buf)
cflag = (cflag & ~(CBAUD | 0o60 | 0o400 | 0o1000)) | BOTHER | CS8 | CSTOPB | CREAD | CLOCAL   # no parity
struct.pack_into("4I", buf, 0, 0, 0, cflag, 0)
struct.pack_into("2I", buf, 36, baud, baud)
fcntl.ioctl(fd, TCSETS2, buf)

end, n = time.time() + 20, 0
while time.time() < end:
    if mode == "pro":
        data = b"\x00" + bytes(frame)
        os.write(fd, b"\x7e\x06" + len(data).to_bytes(2, "little") + data + b"\xe7")
    else:
        fcntl.ioctl(fd, 0x5427)          # TIOCSBRK
        time.sleep(0.0002)
        fcntl.ioctl(fd, 0x5428)          # TIOCCBRK
        os.write(fd, b"\x00" + bytes(frame))
    n += 1
    time.sleep(0.03)
print(f"sent {n} {mode} frames at {baud} baud with {vals}")
