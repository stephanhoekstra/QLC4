"""PIX-144 pair (48-channel mode): pixel index 0-15 = A1..A8, B1..B8."""
PIX = (3, 6)                        # bar A, bar B fixture IDs
DIMMER = [h * 6 for h in range(8)]  # head dimmer channel per head


def pix_dimmers(levels):
    """levels: {pixel: 0-255} or an iterable of pixels at full. Returns {fixture: {dimmer ch: value}}, all 16 set."""
    if not isinstance(levels, dict):
        levels = {p: 255 for p in levels}
    return {fx: {DIMMER[h]: levels.get(b * 8 + h, 0) for h in range(8)} for b, fx in enumerate(PIX)}


ALL = pix_dimmers(range(16))
