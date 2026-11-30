#!/usr/bin/env python3
"""Run the battle setup verdict parser on complete, noisy and truncated packets."""

import sys

from rom_harness import Harness, find_build, load_symbols


def main():
    rom, sym = ((sys.argv[1], sys.argv[1][:-4] + '.sym') if len(sys.argv) > 1
                else find_build())
    symbols = load_symbols(sym)
    h = Harness(rom, symbols)
    start = h.addr('wLinkVerdictRecv')
    size = start - h.addr('wLinkVerdictSend')
    preamble, idle, ok, bad = 0xfd, 0xfe, 0x1a, 0x15
    ready = [ok] * 4
    normal = [preamble] * 6
    cases = (
        ('clean', normal + ready, True),
        ('observed stall', [idle] + normal + ready, True),
        ('extra framing and one damaged copy', [idle, preamble, idle] + normal + [idle, ok, ok, ok], True),
        ('last complete window', [preamble] * (size - 4) + ready, True),
        ('mixed verdicts', normal + [bad, ok, bad, ok], False),
        ('peer rejects', normal + [bad] * 4, False),
        ('no framing before invalid payload', [0] + normal + ready, False),
        ('truncated verdict', [preamble] * (size - 3) + ready[:3], False),
        ('framing only', [idle, preamble] * (size // 2), False),
    )
    try:
        for name, data, accepted in cases:
            packet = bytes(data).ljust(size, b'\0')
            for i, value in enumerate(packet + bytes(ready)):
                h.mem[start + i] = value  # valid-looking data just outside the packet
            h.call('LinkFailsafe_VerifySetup.CheckPeerVerdict')
            assert (not h.reg.F & 0x10) == accepted, name
    finally:
        h.stop()
    print(f'{len(cases)} link setup verdict cases passed')


if __name__ == '__main__':
    main()
