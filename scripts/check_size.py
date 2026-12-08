#!/usr/bin/env python3
"""Estimate whether Gmail will clip an HTML email (stdlib only).

Gmail truncates messages whose HTML exceeds ~102KB and shows
"[Message clipped] View entire message". Which also hides your footer
(unsubscribe!) and any open-tracking pixel placed at the bottom.

The file you send is not the file that arrives: your ESP rewrites every
link for click tracking and may inject a pixel/footer. This script reports
the raw size AND an estimate with that overhead.

Usage:
  python3 scripts/check_size.py email.html
  python3 scripts/check_size.py email.html --per-link 120 --esp-overhead 2048

Exit code 1 if the estimate is over the limit.
"""
import argparse
import re
import sys

LIMIT = 102 * 1024       # 104,448 bytes. Gmail's practical clip point
WARN_AT = 90 * 1024      # leave headroom for ESP rewrites


def measure(html, per_link=100, esp_overhead=1500):
    raw = len(html.encode("utf-8"))
    links = len(re.findall(r"<a\b[^>]*\bhref\s*=", html, re.I))
    est = raw + links * per_link + esp_overhead
    return raw, links, est


def kb(n):
    return "%.1f KB" % (n / 1024.0)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("input")
    p.add_argument("--per-link", type=int, default=100, help="bytes added per tracked link (default 100)")
    p.add_argument("--esp-overhead", type=int, default=1500, help="bytes your ESP injects (default 1500)")
    a = p.parse_args(argv)
    with open(a.input, encoding="utf-8") as f:
        html = f.read()
    raw, links, est = measure(html, a.per_link, a.esp_overhead)
    bar_len = 30
    filled = min(bar_len, int(bar_len * est / LIMIT))
    bar = "#" * filled + "." * (bar_len - filled)
    print("file          %s" % a.input)
    print("raw size      %s (%d bytes)" % (kb(raw), raw))
    print("links         %d  (+%d bytes each for click tracking)" % (links, a.per_link))
    print("estimated     %s after ESP processing" % kb(est))
    print("gmail limit   %s  [%s] %d%%" % (kb(LIMIT), bar, round(100.0 * est / LIMIT)))
    if est > LIMIT:
        print("RESULT        CLIPPED. Gmail will truncate this. Cut content, minify, or split the email.")
        return 1
    if est > WARN_AT:
        print("RESULT        TIGHT. Under the limit but with little headroom. Consider trimming.")
        return 0
    print("RESULT        OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
