#!/usr/bin/env python3
"""Strip an HTML email down to a readable plain-text alternative (stdlib only).

- Drops <head>, <style>, <script>, HTML comments (so Outlook-only MSO/VML
  markup never leaks in) and anything hidden (display:none, mso-hide:all,
  the hidden attribute). Which removes the preheader and dark-mode logo.
- Links become  "Link text (https://url)"; bare URLs stay bare.
- h1 is underlined with "=", h2 with "-", <hr> becomes a rule, <li> gets "- ".
- Paragraphs are wrapped at 72 columns; URLs are never broken.

Always read the output before shipping: a generated text part is a draft,
not a substitute for a human (or agent) edit.

Usage:
  python3 scripts/to_text.py email.html -o email.txt
"""
import argparse
import html as htmlmod
import re
import sys
import textwrap
from html.parser import HTMLParser

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
SKIP_TAGS = {"head", "style", "script", "title", "noscript", "template"}
BLOCK = {"p", "div", "table", "tr", "td", "th", "ul", "ol", "blockquote", "center", "section", "article",
         "header", "footer", "h1", "h2", "h3", "h4", "h5", "h6", "li", "tbody", "thead"}
INVISIBLE_CHARS = re.compile("[­͏​‌‍⁠﻿]")
WIDTH = 72


def is_hidden(attrs):
    style = (attrs.get("style") or "").replace(" ", "").lower()
    return ("display:none" in style or "mso-hide:all" in style or "hidden" in attrs
            or "max-height:0" in style and "overflow:hidden" in style)


class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []        # (tag, skipping)
        self.out = []          # list of chunks; "\n" markers are structural
        self.links = []        # stack of [href, text_chunks]
        self.heading = None    # (level, chunks)
        self.list_stack = []   # "ul" / ["ol", n]

    # ------------------------------------------------------------ helpers
    @property
    def skipping(self):
        return bool(self.stack) and self.stack[-1][1]

    def emit(self, text):
        if self.links:
            self.links[-1][1].append(text)
        elif self.heading is not None:
            self.heading[1].append(text)
        else:
            self.out.append(text)

    def brk(self, n=1):
        self.out.append("\n" * n)

    # ------------------------------------------------------------ parser API
    def handle_starttag(self, tag, attrs_list):
        attrs = {k.lower(): (v or "") for k, v in attrs_list}
        parent_skip = self.skipping
        skip = parent_skip or tag in SKIP_TAGS or is_hidden(attrs)
        if tag in VOID:
            if skip:
                return
            if tag == "br":
                self.emit("\n")
            elif tag == "hr":
                self.brk(2)
                self.out.append("-" * 40)
                self.brk(2)
            elif tag == "img" and self.links:
                alt = attrs.get("alt", "").strip()
                if alt:
                    self.emit(alt)
            return
        self.stack.append((tag, skip))
        if skip:
            return
        if tag in BLOCK:
            self.brk(2 if tag in ("p", "h1", "h2", "h3", "table", "blockquote") else 1)
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.heading = (int(tag[1]), [])
        elif tag == "a":
            self.links.append([attrs.get("href", "").strip(), []])
        elif tag == "ul":
            self.list_stack.append("ul")
        elif tag == "ol":
            self.list_stack.append(["ol", 0])
        elif tag == "li":
            cur = self.list_stack[-1] if self.list_stack else "ul"
            if isinstance(cur, list):
                cur[1] += 1
                self.out.append("%d. " % cur[1])
            else:
                self.out.append("- ")

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        # pop to the matching open tag (tolerates sloppy markup)
        if not any(t == tag for t, _ in self.stack):
            return
        while self.stack:
            t, skip = self.stack.pop()
            if t == tag:
                break
        if skip:
            return
        if tag == "a" and self.links:
            href, chunks = self.links.pop()
            text = re.sub(r"\s+", " ", "".join(chunks)).strip()
            if not href or href.startswith("#"):
                rendered = text
            elif href.startswith("mailto:") and text == href[7:]:
                rendered = text
            elif text == href or not text:
                rendered = href
            else:
                rendered = "%s (%s)" % (text, href)
            self.emit(rendered)
        elif tag.startswith("h") and len(tag) == 2 and tag[1].isdigit() and self.heading is not None:
            level, chunks = self.heading
            self.heading = None
            text = re.sub(r"\s+", " ", "".join(chunks)).strip()
            self.out.append(text)
            if level == 1:
                self.out.append("\n" + "=" * min(len(text), WIDTH))
            elif level == 2:
                self.out.append("\n" + "-" * min(len(text), WIDTH))
            self.brk(2)
        elif tag in ("ul", "ol") and self.list_stack:
            self.list_stack.pop()
            self.brk(2)
        elif tag == "li":
            pass  # next <li> (or </ul>) supplies the line break
        elif tag in BLOCK:
            self.brk(2 if tag in ("p", "table", "blockquote") else 1)

    def handle_data(self, data):
        if self.skipping:
            return
        text = INVISIBLE_CHARS.sub("", data.replace("\xa0", " "))
        text = re.sub(r"[ \t\r\n\f]+", " ", text)
        if text:
            self.emit(text)

    def handle_comment(self, data):
        pass  # MSO conditionals and VML live here: never part of the text version


def wrap_paragraph(par):
    lines = []
    for line in par.split("\n"):
        line = line.strip()
        if not line:
            continue
        if re.fullmatch(r"[=\-]{3,}", line):
            lines.append(line)
            continue
        indent = "  " if re.match(r"^(- |\d+\. )", line) else ""
        lines.extend(textwrap.wrap(line, WIDTH, break_long_words=False, break_on_hyphens=False,
                                   subsequent_indent=indent) or [""])
    return "\n".join(lines)


def html_to_text(html):
    p = TextExtractor()
    p.feed(html)
    p.close()
    raw = "".join(p.out)
    raw = htmlmod.unescape(raw)
    raw = re.sub(r"[ \t]+\n", "\n", raw)
    raw = re.sub(r"\n[ \t]+", "\n", raw)
    raw = re.sub(r"\n{3,}", "\n\n", raw).strip()
    paragraphs = [wrap_paragraph(par) for par in raw.split("\n\n")]
    text = "\n\n".join(par for par in paragraphs if par.strip())
    return text + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input")
    ap.add_argument("-o", "--output", help="write here (default: stdout)")
    a = ap.parse_args(argv)
    with open(a.input, encoding="utf-8") as f:
        text = html_to_text(f.read())
    if a.output:
        with open(a.output, "w", encoding="utf-8") as f:
            f.write(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
