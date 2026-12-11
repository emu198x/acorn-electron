#!/usr/bin/env python3
"""Build synthetic, fully-free firmware images that prove a machine boots.

Most machines here need their manufacturer's ROM to reach a prompt, and that
ROM cannot be copied to a public CI runner. So the claim that matters most —
"does this machine start at all" — is the one public CI can least often
check.

A synthetic firmware image answers a weaker but real version of it. Every
machine crate takes its ROM as bytes, so the ROM socket can hold code this
project wrote. That proves the reset vector is fetched, the ROM is readable
where the memory map says it is, the CPU executes, the video chip takes its
programming, and a frame reaches the framebuffer.

**It does not prove the manufacturer's firmware boots.** That is a different
and stronger claim, available only where the real ROM may be distributed —
the Sinclair and Amstrad line, which boots its own firmware in CI. The two
should be worded differently wherever they are reported.

## The Acorn Electron images

A firmware image that programs the ULA palette, a control image that spins
immediately without touching any hardware, and a zero-filled BASIC ROM.

`--check` rebuilds the images and compares them with the committed files
instead of writing, for CI.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).parent

def _6502_rom(program: bytes, size: int, base: int) -> bytes:
    """A 6502 ROM with its reset vector pointed at the first byte."""
    rom = bytearray(b"\xFF" * size)
    rom[:len(program)] = program
    vector = size - 4
    rom[vector] = base & 0xFF
    rom[vector + 1] = base >> 8
    return bytes(rom)

def acorn_electron() -> bytes:
    """Acorn Electron, 16 KiB OS ROM at `$C000`.

    The screen is never filled, and filling it would prove nothing: the ULA
    powers on with all eight palette registers at `$FF`, which decodes to
    **all sixteen logical colours white**. Attempts filling screen RAM with
    `$FF` and then `$00` both left the frame 100% white, because screen
    content was invisible rather than unwritten.

    So this writes the palette instead. The ULA stores each register
    inverted (`written EOR $FF`), and the logical-to-physical mapping is
    scrambled across register *pairs* — red, green and blue for one colour
    come from individual, non-contiguous bits of two registers. Working
    backwards through that decode, every logical colour is red when the even
    registers store `$00` and the odd ones store `$0F`, which means writing
    `$FF` and `$F0`.
    """
    code = bytearray([0x78])                       # sei
    code += bytes([0xA9, 0xFF])                    # lda #$FF -> stored $00
    for addr in (0x08, 0x0A, 0x0C, 0x0E):
        code += bytes([0x8D, addr, 0xFE])          # sta $FE08/0A/0C/0E
    code += bytes([0xA9, 0xF0])                    # lda #$F0 -> stored $0F
    for addr in (0x09, 0x0B, 0x0D, 0x0F):
        code += bytes([0x8D, addr, 0xFE])
    here = len(code)
    code += bytes([0x4C, (0xC000 + here) & 0xFF, (0xC000 + here) >> 8])
    return _6502_rom(bytes(code), 0x4000, 0xC000)


def acorn_electron_control() -> bytes:
    return _6502_rom(bytes([0x78, 0x4C, 0x01, 0xC0]), 0x4000, 0xC000)


def zero_rom(size: int) -> bytes:
    return b"\x00" * size


# name -> builder.
IMAGES = {
    "acorn-electron.rom": acorn_electron,
    "acorn-electron-control.rom": acorn_electron_control,
    "acorn-electron-basic.rom": lambda: zero_rom(0x4000),
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=HERE)
    parser.add_argument(
        "--check",
        action="store_true",
        help="rebuild and compare with the committed images instead of writing",
    )
    args = parser.parse_args()

    drifted = []
    for name, builder in sorted(IMAGES.items()):
        path = args.out_dir / name
        image = builder()
        if args.check:
            current = path.read_bytes() if path.exists() else b""
            if current != image:
                drifted.append(name)
        else:
            path.write_bytes(image)
            print(f"wrote {path} ({len(image)} bytes)")

    if drifted:
        print(f"synthetic firmware images have drifted: {', '.join(drifted)}", file=sys.stderr)
        print(
            "Run `python3 test-data/synthetic-firmware/build-synthetic-firmware.py` and commit.",
            file=sys.stderr,
        )
        return 1
    if args.check:
        print(f"synthetic firmware images are current ({len(IMAGES)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
