#!/usr/bin/env python3
"""E1.31 -> DMX bridge for the Pi. QLC+ 4.14.1's DMX USB plugin can't drive the Eurolite (Enttec-Pro style,
FT232R) dongle on Linux, but the kernel ftdi_sio driver can. QLC+ sends universe 1 as E1.31 unicast to
127.0.0.1:5569; this forwards each frame to /dev/ttyUSB0 as an Enttec Pro "send DMX" packet (label 6)
at 250000 baud 8N2. Runs as the systemd service qlc-dmx-bridge."""
import fcntl, os, socket, struct, sys, time

PORT, DEV, BAUD = 5569, "/dev/ttyUSB0", 250000
TCGETS2, TCSETS2 = 0x802C542A, 0x402C542B
BOTHER, CBAUD, CS8, CSTOPB, CREAD, CLOCAL = 0o010000, 0o010017, 0o60, 0o100, 0o200, 0o4000


def open_dongle():
    while True:
        try:
            fd = os.open(DEV, os.O_RDWR | os.O_NOCTTY)
            buf = bytearray(44)
            fcntl.ioctl(fd, TCGETS2, buf)
            cflag = struct.unpack_from("4I", buf)[2]
            cflag = (cflag & ~(CBAUD | 0o60 | 0o400 | 0o1000)) | BOTHER | CS8 | CSTOPB | CREAD | CLOCAL
            struct.pack_into("4I", buf, 0, 0, 0, cflag, 0)
            struct.pack_into("2I", buf, 36, BAUD, BAUD)
            fcntl.ioctl(fd, TCSETS2, buf)
            print(f"opened {DEV}", flush=True)
            return fd
        except OSError as e:
            print(f"waiting for {DEV}: {e}", flush=True)
            time.sleep(2)


def pro_packet(slots):
    data = b"\x00" + bytes(slots).ljust(512, b"\x00")[:512]
    return b"\x7e\x06" + len(data).to_bytes(2, "little") + data + b"\xe7"


def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("127.0.0.1", PORT))
    sock.settimeout(1.0)
    fd, slots = open_dongle(), b""
    while True:
        try:
            pkt, _ = sock.recvfrom(1024)
            if len(pkt) > 126 and pkt[4:16] == b"ASC-E1.17\x00\x00\x00" and pkt[125] == 0:
                count = int.from_bytes(pkt[123:125], "big") - 1
                slots = pkt[126:126 + count]
        except socket.timeout:
            pass                      # resend the last frame once a second when QLC+ is quiet
        try:
            os.write(fd, pro_packet(slots))
        except OSError as e:
            print(f"write failed: {e}; reopening", flush=True)
            os.close(fd)
            fd = open_dongle()


if __name__ == "__main__":
    main()
