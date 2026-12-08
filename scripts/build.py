#!/usr/bin/env python3
"""One-shot pipeline: inline CSS -> plain text -> validate -> size check.

  python3 scripts/build.py path/to/email.src.html --out dist/ --name launch

writes  dist/launch.html  (inlined, optionally minified)
        dist/launch.txt   (plain-text alternative. Review it!)
and prints the validation report and Gmail clip estimate.

Options
  --all       inline every <style> block, not only <style data-inline>
  --minify    strip indentation and non-conditional comments (keeps MSO <!--[if ...]> blocks)
  --keep-txt  don't overwrite an existing hand-edited .txt
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_size  # noqa: E402
import inline_css  # noqa: E402
import to_text  # noqa: E402
import validate  # noqa: E402


def minify(html):
    # drop ordinary comments, keep conditional comments (<!--[if ...]> / <![endif]--> / <!-->)
    def keep(m):
        body = m.group(0)
        return body if ("[if" in body or "[endif]" in body) else ""
    html = re.sub(r"<!--.*?-->", keep, html, flags=re.S)
    html = re.sub(r"\n[ \t]+", "\n", html)
    html = re.sub(r"\n{2,}", "\n", html)
    return html.strip() + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("input")
    p.add_argument("--out", default="dist")
    p.add_argument("--name", help="output base name (default: input name without .src/.html)")
    p.add_argument("--all", action="store_true")
    p.add_argument("--minify", action="store_true")
    p.add_argument("--keep-txt", action="store_true")
    a = p.parse_args(argv)

    with open(a.input, encoding="utf-8") as f:
        html = f.read()
    name = a.name or re.sub(r"(\.src)?\.html?$", "", os.path.basename(a.input))
    os.makedirs(a.out, exist_ok=True)
    html_out = os.path.join(a.out, name + ".html")
    txt_out = os.path.join(a.out, name + ".txt")

    html, touched, kept = inline_css.inline(html, process_all=a.all)
    print("[1/4] inline     %d element(s) styled%s" % (touched, ("; kept in <style>: " + "; ".join(kept)) if kept else ""))
    if a.minify:
        before = len(html.encode("utf-8"))
        html = minify(html)
        print("      minify     %d -> %d bytes" % (before, len(html.encode("utf-8"))))
    with open(html_out, "w", encoding="utf-8") as f:
        f.write(html)

    if a.keep_txt and os.path.exists(txt_out):
        print("[2/4] text       kept existing %s" % txt_out)
    else:
        with open(txt_out, "w", encoding="utf-8") as f:
            f.write(to_text.html_to_text(html))
        print("[2/4] text       wrote %s (review and polish it)" % txt_out)

    print("[3/4] validate")
    rep = validate.check(html_out, txt_out)
    for level, msg in rep.items:
        print("      %-5s %s" % (level, msg))

    print("[4/4] size")
    raw, links, est = check_size.measure(html)
    print("      raw %.1f KB, ~%.1f KB after ESP link tracking (%d links); Gmail clips at 102 KB"
          % (raw / 1024.0, est / 1024.0, links))
    print("\n%s\n%s" % (html_out, txt_out))
    return 1 if rep.count("ERROR") or est > check_size.LIMIT else 0


if __name__ == "__main__":
    sys.exit(main())
