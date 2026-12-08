#!/usr/bin/env python3
"""Validate an HTML email against inbox-ready's compatibility rules (stdlib only).

Checks the things that silently break email in real clients:
  structure   doctype, lang, charset, viewport, x-apple-disable-message-reformatting,
              color-scheme meta, <title>, VML namespaces when VML is used
  layout      every <table> has role="presentation" + cellpadding/cellspacing/border="0";
              no flex/grid/position/float; MSO ghost table present
  css         no un-inlined data-inline <style> left behind; no rem/em/vw units inline
  images      alt (always), width attribute, display:block, https absolute src
  buttons     styled <a> buttons have a VML or bgcolor-cell fallback for Outlook
  content     preheader right after <body>; visible unsubscribe (unless <body data-email-type="transactional">); no href="#"/empty links;
              unresolved {{merge_tags}} listed; size under Gmail's 102KB clip
  plain text  (with --text) exists, non-trivial, contains unsubscribe info
  copy        em/en dashes and stock AI phrasing in the visible text (warnings)
  forbidden   <script>, <form>, <iframe>, <video>, <object>, <embed>

Usage:
  python3 scripts/validate.py email.html --text email.txt
  python3 scripts/validate.py templates/*.html          # several files
  python3 scripts/validate.py email.html --strict       # warnings fail too

Exit code 1 on any ERROR (or WARN with --strict).
"""
import argparse
import os
import re
import sys
from html.parser import HTMLParser

LIMIT = 102 * 1024
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
FORBIDDEN = {"script", "form", "iframe", "video", "object", "embed", "audio", "input", "button"}


# Words and phrases that make copy read as machine-written. Warnings, not errors:
# a human editor should make the call. Extend the list for your own house style.
SLOP = [
    "delve", "seamless", "seamlessly", "elevate", "unlock", "unleash", "leverage", "harness",
    "game-changer", "game changer", "revolutionize", "revolutionise", "cutting-edge", "state-of-the-art",
    "robust", "empower", "supercharge", "effortless", "effortlessly", "streamline", "embark",
    "tapestry", "testament", "in today's", "ever-evolving", "fast-paced", "look no further",
    "whether you're", "we're thrilled", "we're excited to announce", "excited to share",
    "next level", "next-level", "world-class", "best-in-class", "all-in-one", "dive in", "dive into",
    "transformative", "holistic", "synergy", "unparalleled", "elevated", "curated experience",
]


class Collector(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.elements = []          # (tag, attrs, parent_tag, parent_attrs)
        self.first_body_child = None
        self.in_body = False
        self.body_attrs = None
        self.title = ""
        self._in_title = False
        self.links = []             # (href, text)
        self._link = None
        self.visible_text = []
        self._hidden_depth = 0

    def handle_starttag(self, tag, attrs_list):
        attrs = {k.lower(): (v if v is not None else "") for k, v in attrs_list}
        parent = self.stack[-1] if self.stack else (None, {})
        self.elements.append((tag, attrs, parent[0], parent[1]))
        if tag == "body":
            self.in_body = True
            self.body_attrs = attrs
        elif self.in_body and self.first_body_child is None:
            self.first_body_child = (tag, attrs)
        if tag == "title":
            self._in_title = True
        if tag == "a":
            self._link = [attrs.get("href"), []]
        if tag not in VOID:
            style = (attrs.get("style") or "").replace(" ", "").lower()
            hidden = "display:none" in style or "mso-hide:all" in style
            self.stack.append((tag, attrs, hidden))
            if hidden:
                self._hidden_depth += 1

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        if tag == "a" and self._link is not None:
            self.links.append((self._link[0], "".join(self._link[1]).strip()))
            self._link = None
        if tag in VOID or not any(t[0] == tag for t in self.stack):
            return
        while self.stack:
            t = self.stack.pop()
            if t[2]:
                self._hidden_depth -= 1
            if t[0] == tag:
                break

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self._link is not None:
            self._link[1].append(data)
        if self.in_body and self._hidden_depth == 0:
            self.visible_text.append(data)


class Report:
    def __init__(self, name):
        self.name, self.items = name, []

    def add(self, level, msg):
        self.items.append((level, msg))

    def err(self, m): self.add("ERROR", m)
    def warn(self, m): self.add("WARN", m)
    def info(self, m): self.add("INFO", m)
    def ok(self, m): self.add("OK", m)

    def count(self, level):
        return sum(1 for lvl, _ in self.items if lvl == level)


def check(path, text_path=None):
    r = Report(path)
    with open(path, encoding="utf-8") as f:
        html = f.read()
    low = html.lower()
    c = Collector()
    c.feed(html)
    c.close()
    els = c.elements

    # ---------------------------------------------------------- structure
    if not low.lstrip().startswith("<!doctype html"):
        r.err("missing <!DOCTYPE html> as the first thing in the file")
    html_el = next((a for t, a, _, _ in els if t == "html"), None)
    if not html_el or not html_el.get("lang"):
        r.warn('<html> has no lang="" (screen readers need it)')
    metas = [a for t, a, _, _ in els if t == "meta"]
    if not any("charset" in m or "charset" in (m.get("content") or "").lower() for m in metas):
        r.err("missing <meta charset=\"utf-8\">")
    if not any((m.get("name") or "").lower() == "viewport" for m in metas):
        r.err("missing viewport meta (mobile clients will zoom out)")
    if not any((m.get("name") or "").lower() == "x-apple-disable-message-reformatting" for m in metas):
        r.warn("missing <meta name=\"x-apple-disable-message-reformatting\"> (iOS Mail may rescale)")
    if not any((m.get("name") or "").lower() == "color-scheme" for m in metas):
        r.warn("missing <meta name=\"color-scheme\" content=\"light dark\"> (dark-mode behaviour unpredictable)")
    if not c.title.strip():
        r.warn("empty <title> (shown by some webmail and 'view in browser')")
    if "<v:" in low and "urn:schemas-microsoft-com:vml" not in low:
        r.err("VML used but xmlns:v=\"urn:schemas-microsoft-com:vml\" not declared")

    # ---------------------------------------------------------- forbidden
    for tag in sorted({t for t, _, _, _ in els if t in FORBIDDEN}):
        r.err("<%s> is unsupported or stripped by major clients" % tag)

    # ---------------------------------------------------------- layout
    tables = [a for t, a, _, _ in els if t == "table"]
    if not tables:
        r.err("no <table> layout found. Email layout must be table-based")
    no_role = sum(1 for a in tables if a.get("role") != "presentation")
    if no_role:
        r.err("%d <table>(s) without role=\"presentation\" (screen readers announce them as data)" % no_role)
    no_reset = sum(1 for a in tables if not all(k in a for k in ("cellpadding", "cellspacing", "border")))
    if no_reset:
        r.warn("%d <table>(s) missing cellpadding/cellspacing/border=\"0\" (default gaps in Outlook)" % no_reset)
    if "<!--[if mso" not in low:
        r.err("no MSO conditional comments. Outlook (Windows) needs a ghost table / fallbacks")
    for t, a, _, _ in els:
        st = (a.get("style") or "").replace(" ", "").lower()
        for bad, why in (("display:flex", "flexbox"), ("display:grid", "CSS grid"),
                         ("display:inline-flex", "flexbox"), ("position:absolute", "absolute positioning"),
                         ("position:fixed", "fixed positioning"), ("float:", "floats")):
            if bad in st:
                r.err("<%s> uses %s (%s). Not supported in Outlook/Gmail; use tables" % (t, bad, why))
        if re.search(r"[\d.](rem|vw|vh)\b", st):
            r.warn("<%s> uses rem/vw/vh units inline. Use px (Outlook ignores them)" % t)
    if re.search(r"<style[^>]*\bdata-inline\b", html, re.I):
        r.err("a <style data-inline> block is still present. Run scripts/inline_css.py")
    widths = [int(m) for m in re.findall(r"max-width:\s*(\d+)px", html)]
    if widths and max(widths) > 680:
        r.warn("content max-width %dpx. Keep the main column around 600px" % max(widths))

    # ---------------------------------------------------------- images
    imgs = [a for t, a, _, _ in els if t == "img"]
    for a in imgs:
        src = a.get("src", "")
        label = os.path.basename(src) or "(no src)"
        if "alt" not in a:
            r.err("<img %s> has no alt attribute (use alt=\"\" for decorative images)" % label)
        if not re.fullmatch(r"\d+", a.get("width", "") or ""):
            r.err("<img %s> needs a numeric width=\"\" attribute (Outlook ignores CSS width)" % label)
        if "display:block" not in (a.get("style") or "").replace(" ", "").lower():
            r.warn("<img %s> lacks display:block (gaps under images in some clients)" % label)
        if src.startswith("http://"):
            r.warn("<img %s> served over http. Use https" % label)
        elif not src.startswith(("https://", "cid:", "{{", "*|", "%%", "[")):
            r.warn("<img %s> has a relative/local src. Host it and use an absolute https URL before sending" % label)
    bg_imgs = re.findall(r"background(?:-image)?\s*:\s*[^;\"]*url\(|\sbackground=\"", html, re.I)
    if bg_imgs and "v:fill" not in low and "v:image" not in low:
        r.warn("background image(s) without VML fallback. Outlook will show only the color")

    # ---------------------------------------------------------- buttons
    has_vml_btn = "v:roundrect" in low or "v:rect" in low
    for t, a, pt, pa in els:
        if t != "a":
            continue
        st = (a.get("style") or "").replace(" ", "").lower()
        if "background" in st and "padding" in st:
            if not (has_vml_btn or (pt in ("td", "th") and (pa.get("bgcolor") or "background" in (pa.get("style") or "")))):
                r.warn("a padded/background <a> button has no Outlook fallback (bgcolor cell or VML roundrect)")
                break

    # ---------------------------------------------------------- links
    bad_links = [h for h, _ in c.links if h is None or h.strip() in ("", "#")]
    if bad_links:
        r.err("%d link(s) with empty or '#' href. Never ship placeholder links" % len(bad_links))
    merge = sorted(set(re.findall(r"\{\{\s*([\w.]+)\s*\}\}", html)))
    if merge:
        r.info("unresolved merge tags (fill them or map them to your ESP's syntax): %s" % ", ".join(merge))
    ex = sorted(set(re.findall(r"https?://(?:www\.)?example\.(?:com|org|net)[^\s\"'<>]*", html)))
    if ex:
        r.warn("example.com URLs present. Replace with real links: %s" % ", ".join(ex[:5]))

    # ---------------------------------------------------------- preheader
    fc = c.first_body_child
    if not fc:
        r.err("no content after <body>")
    else:
        st = (fc[1].get("style") or "").replace(" ", "").lower()
        if "display:none" in st or "max-height:0" in st:
            r.ok("preheader present as first element after <body>")
            pre = re.search(r"<body[^>]*>\s*<(div|span)[^>]*>(.*?)</\1>", html, re.S | re.I)
            pre_text = re.sub(r"<[^>]+>|&[#\w]+;", "", pre.group(2) if pre else "").strip() if pre else ""
            pre_text = re.sub("[͏​-‍⁠﻿  ­]", "", pre_text).strip()
            if not pre_text:
                r.err("preheader is empty. Write 40-130 characters that extend the subject line")
            elif len(pre_text) > 150:
                r.warn("preheader is %d chars. Most clients show ~40-130" % len(pre_text))
        else:
            r.err("no hidden preheader immediately after <body> (inbox will show random body text)")

    # ---------------------------------------------------------- footer
    visible = re.sub(r"\s+", " ", " ".join(c.visible_text)).lower()
    transactional = ((c.body_attrs or {}).get("data-email-type") or "").lower() == "transactional"
    if transactional:
        r.info("marked transactional (<body data-email-type=\"transactional\">): marketing unsubscribe not required. "
               "Keep the content strictly about the transaction")
    elif "unsubscribe" not in visible:
        r.err("no visible 'unsubscribe' text. Required (CAN-SPAM/GDPR, Gmail/Yahoo bulk sender rules)")
    elif not any("unsubscribe" in (t or "").lower() or "unsub" in (h or "").lower() for h, t in c.links):
        r.err("'unsubscribe' text is not a link")

    # ---------------------------------------------------------- copy style
    if "\u2014" in visible or "\u2013" in visible or " -- " in visible:
        n = visible.count("\u2014") + visible.count("\u2013") + visible.count(" -- ")
        r.warn("%d em/en dash(es) in the copy. Use a full stop, comma or colon instead" % n)
    found = sorted({w for w in SLOP if re.search(r"(?<![\w-])%s(?![\w-])" % re.escape(w), visible)})
    if found:
        r.warn("stock phrasing that reads as AI-written: %s. Say the specific thing instead" % ", ".join(found))

    # ---------------------------------------------------------- size
    size = len(html.encode("utf-8"))
    if size > LIMIT:
        r.err("HTML is %.1f KB. Gmail clips above 102 KB" % (size / 1024.0))
    elif size > 90 * 1024:
        r.warn("HTML is %.1f KB. Close to Gmail's 102 KB clip once links are tracked" % (size / 1024.0))
    else:
        r.ok("size %.1f KB (Gmail clips at 102 KB)" % (size / 1024.0))

    # ---------------------------------------------------------- plain text
    if text_path:
        if not os.path.exists(text_path):
            r.err("plain-text file %s not found" % text_path)
        else:
            with open(text_path, encoding="utf-8") as f:
                txt = f.read()
            if len(txt.strip()) < 80:
                r.err("plain-text version is nearly empty")
            elif "unsubscribe" not in txt.lower() and not transactional:
                r.err("plain-text version has no unsubscribe line")
            else:
                r.ok("plain-text version present (%d chars)" % len(txt))
    if not r.count("ERROR"):
        r.ok("table layout + role=presentation + MSO conditionals present")
    return r


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("files", nargs="+", help="HTML file(s)")
    p.add_argument("--text", help="plain-text alternative (single-file mode). "
                                  "With several files, a sibling .txt is used automatically.")
    p.add_argument("--strict", action="store_true", help="treat warnings as failures")
    p.add_argument("-q", "--quiet", action="store_true", help="hide OK/INFO lines")
    a = p.parse_args(argv)
    failed = False
    for path in a.files:
        txt = a.text if (a.text and len(a.files) == 1) else None
        if not txt:
            sib = os.path.splitext(path)[0] + ".txt"
            txt = sib if os.path.exists(sib) else None
        rep = check(path, txt)
        print("== %s" % path)
        for level, msg in rep.items:
            if a.quiet and level in ("OK", "INFO"):
                continue
            print("  %-5s %s" % (level, msg))
        e, w = rep.count("ERROR"), rep.count("WARN")
        print("  -> %d error(s), %d warning(s)\n" % (e, w))
        if e or (a.strict and w):
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
