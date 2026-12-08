#!/usr/bin/env python3
"""WCAG 2.x contrast ratio checker (stdlib only).

Usage:
  python3 scripts/contrast.py "#1A1D29" "#FFFFFF"
  python3 scripts/contrast.py --show-math "#4F46E5" "#FFFFFF"

Exit code 1 if the pair fails WCAG AA for normal text (4.5:1).
"""
import argparse
import sys


def parse_hex(value):
    v = value.strip().lstrip("#")
    if len(v) == 3:
        v = "".join(c * 2 for c in v)
    if len(v) != 6:
        raise ValueError("expected #RGB or #RRGGBB, got %r" % value)
    return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))


def channel(c8):
    c = c8 / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luminance(rgb):
    r, g, b = (channel(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(fg, bg):
    l1, l2 = luminance(parse_hex(fg)), luminance(parse_hex(bg))
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def grade(r):
    if r >= 7:
        return "AAA"
    if r >= 4.5:
        return "AA"
    if r >= 3:
        return "AA-large-only"
    return "FAIL"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("fg")
    p.add_argument("bg")
    p.add_argument("--show-math", action="store_true", help="print the luminance working")
    a = p.parse_args(argv)
    r = ratio(a.fg, a.bg)
    if a.show_math:
        for name, hx in (("fg", a.fg), ("bg", a.bg)):
            rgb = parse_hex(hx)
            lin = [channel(c) for c in rgb]
            print("%s %s  rgb=%s  linear=(%.4f, %.4f, %.4f)  L=%.4f"
                  % (name, hx.upper(), rgb, lin[0], lin[1], lin[2], luminance(rgb)))
        l1, l2 = luminance(parse_hex(a.fg)), luminance(parse_hex(a.bg))
        hi, lo = max(l1, l2), min(l1, l2)
        print("ratio = (%.4f + 0.05) / (%.4f + 0.05) = %.2f" % (hi, lo, r))
    print("%s on %s: %.2f:1  %s" % (a.fg.upper(), a.bg.upper(), r, grade(r)))
    return 0 if r >= 4.5 else 1


if __name__ == "__main__":
    sys.exit(main())
