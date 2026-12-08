#!/usr/bin/env python3
"""Inline a <style> block into style="" attributes (stdlib only).

Email clients (notably Gmail in some contexts, and many forwarding paths)
strip or ignore <style>. This moves simple rules onto the elements they
match, so the email still looks right when the <head> CSS is gone.

What gets inlined
  Rules whose selectors are simple compound selectors:
    p   .btn   #hero   td.cell   a.link.primary   (comma groups are fine)
What stays in <style> (progressive enhancement)
  @media / @font-face / @supports / any @-rule, pseudo-classes (:hover),
  attribute selectors ([data-ogsc]), descendant/child selectors (u + #body a).

Which <style> blocks are processed
  By default only blocks marked  <style data-inline> ... </style>.
  Your head "reset + media query" block stays untouched. Pass --all to
  process every <style> block (like Juice/Premailer).

Precedence follows CSS: specificity, then source order; existing inline
declarations beat stylesheet ones unless the stylesheet one is !important.

Extras (disable with --no-attrs): copies background-color to a bgcolor=""
attribute on table/td/th, and px width to width="" on <img> (Outlook reads
attributes, not CSS).

Usage:
  python3 scripts/inline_css.py email.src.html -o email.html
  python3 scripts/inline_css.py email.html --all -o email.inlined.html
"""
import argparse
import re
import sys

COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
RAW_BLOCK_RE = re.compile(r"<(style|script)\b([^>]*)>(.*?)</\1\s*>", re.S | re.I)
START_TAG_RE = re.compile(r"<([a-zA-Z][a-zA-Z0-9:-]*)((?:\s+[^\s=/>]+(?:\s*=\s*(?:\"[^\"]*\"|'[^']*'|[^\s>]+))?)*)\s*(/?)>")
ATTR_RE = re.compile(r"([^\s=/>]+)(?:\s*=\s*(?:\"([^\"]*)\"|'([^']*)'|([^\s>]+)))?")
SIMPLE_SEL_RE = re.compile(r"^([a-zA-Z][a-zA-Z0-9-]*|\*)?((?:[#.][A-Za-z_][\w-]*)*)$")


# ---------------------------------------------------------------- CSS parsing
def strip_css_comments(css):
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


def split_top_level(css):
    """Yield ('rule', selectors, body) or ('raw', text) for each top-level item."""
    i, n = 0, len(css)
    while i < n:
        while i < n and css[i].isspace():
            i += 1
        if i >= n:
            break
        if css[i] == "@":
            # at-rule: either "...;" or "... { nested }"
            j = i
            while j < n and css[j] not in "{;":
                j += 1
            if j < n and css[j] == ";":
                yield ("raw", css[i:j + 1])
                i = j + 1
                continue
            depth, k = 0, j
            while k < n:
                if css[k] == "{":
                    depth += 1
                elif css[k] == "}":
                    depth -= 1
                    if depth == 0:
                        break
                k += 1
            yield ("raw", css[i:k + 1])
            i = k + 1
            continue
        j = css.find("{", i)
        if j == -1:
            break
        k = css.find("}", j)
        if k == -1:
            k = n
        yield ("rule", css[i:j].strip(), css[j + 1:k].strip())
        i = k + 1


def parse_declarations(body):
    """'color:red; background:url(a;b)' -> [(prop, value, important)]"""
    out, buf, depth, quote = [], "", 0, None
    for ch in body + ";":
        if quote:
            buf += ch
            if ch == quote:
                quote = None
            continue
        if ch in "\"'":
            quote = ch
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == ";" and depth == 0:
            if ":" in buf:
                prop, val = buf.split(":", 1)
                prop, val = prop.strip().lower(), val.strip()
                imp = False
                if re.search(r"!\s*important\s*$", val, re.I):
                    imp = True
                    val = re.sub(r"\s*!\s*important\s*$", "", val, flags=re.I)
                if prop and val:
                    out.append((prop, val, imp))
            buf = ""
        else:
            buf += ch
    return out


def parse_selector(sel):
    """Return (tag, id, classes, specificity) or None if not simple."""
    m = SIMPLE_SEL_RE.match(sel)
    if not m or not sel:
        return None
    tag = m.group(1)
    rest = m.group(2) or ""
    ids = re.findall(r"#([\w-]+)", rest)
    classes = re.findall(r"\.([\w-]+)", rest)
    if len(ids) > 1:
        return None
    tag = None if tag in (None, "*") else tag.lower()
    spec = (len(ids), len(classes), 1 if tag else 0)
    return tag, (ids[0] if ids else None), classes, spec


# ------------------------------------------------------------ HTML handling
def parse_attrs(attr_text):
    attrs = {}
    for m in ATTR_RE.finditer(attr_text or ""):
        name = m.group(1).lower()
        val = next((g for g in m.group(2, 3, 4) if g is not None), "")
        attrs.setdefault(name, val)
    return attrs


def matches(tag_name, attrs, sel):
    tag, ident, classes, _ = sel
    if tag and tag != tag_name.lower():
        return False
    if ident and attrs.get("id") != ident:
        return False
    if classes:
        have = set((attrs.get("class") or "").split())
        if not all(c in have for c in classes):
            return False
    return True


def serialize(decls):
    return "; ".join("%s: %s%s" % (p, v, " !important" if imp else "") for p, (v, imp) in decls.items()) + ";"


def set_attr(tag_src, name, value):
    """Replace or add attribute `name` on a start-tag source string."""
    pat = re.compile(r"(\s%s\s*=\s*)(\"[^\"]*\"|'[^']*'|[^\s>]+)" % re.escape(name), re.I)
    quoted = '"%s"' % value.replace('"', "'")
    if pat.search(tag_src):
        return pat.sub(lambda m: m.group(1) + quoted, tag_src, count=1)
    return re.sub(r"\s*(/?)>$", lambda m: ' %s=%s%s>' % (name, quoted, (" " + m.group(1)) if m.group(1) else ""), tag_src, count=1)


def inline(html, process_all=False, add_attrs=True):
    rules, order = [], 0
    kept_notes = []

    def handle_style(m):
        nonlocal order
        tag, attrs_src, css = m.group(1), m.group(2), m.group(3)
        if tag.lower() != "style":
            return m.group(0)
        marked = re.search(r"\bdata-inline\b", attrs_src or "", re.I)
        if not (marked or process_all):
            return m.group(0)
        keep = []
        for item in split_top_level(strip_css_comments(css)):
            if item[0] == "raw":
                keep.append(item[1])
                continue
            _, selectors, body = item
            decls = parse_declarations(body)
            leftover = []
            for s in (x.strip() for x in selectors.split(",")):
                parsed = parse_selector(s)
                if parsed is None:
                    leftover.append(s)
                    continue
                rules.append((parsed, order, decls))
                order += 1
            if leftover:
                kept_notes.append(", ".join(leftover))
                keep.append("%s { %s }" % (", ".join(leftover), body))
        attrs_clean = re.sub(r"\s*\bdata-inline\b(=\"[^\"]*\")?", "", attrs_src or "", flags=re.I)
        if not keep:
            return ""
        return "<style%s>\n%s\n</style>" % (attrs_clean, "\n".join(keep))

    # Pass 1: harvest rules from style blocks (outside comments).
    pieces = re.split(r"(<!--.*?-->)", html, flags=re.S)
    for idx, piece in enumerate(pieces):
        if idx % 2 == 0:
            pieces[idx] = RAW_BLOCK_RE.sub(handle_style, piece)
    html = "".join(pieces)

    if not rules:
        return html, 0, kept_notes

    touched = 0

    def handle_tag(m):
        nonlocal touched
        name, attr_src = m.group(1), m.group(2)
        attrs = parse_attrs(attr_src)
        hits = [(sel[3], o, d) for sel, o, d in rules if matches(name, attrs, sel)]
        if not hits:
            return m.group(0)
        hits.sort(key=lambda h: (h[0], h[1]))
        merged = {}
        for _, _, decls in hits:
            for prop, val, imp in decls:
                if prop in merged and merged[prop][1] and not imp:
                    continue
                merged[prop] = (val, imp)
        for prop, val, imp in parse_declarations(attrs.get("style", "")):
            if prop in merged and merged[prop][1] and not imp:
                continue
            merged.pop(prop, None)  # re-insert so inline order is preserved last
            merged[prop] = (val, imp)
        src = set_attr(m.group(0), "style", serialize(merged))
        if add_attrs:
            lname = name.lower()
            bg = merged.get("background-color") or merged.get("background")
            if lname in ("table", "td", "th") and bg and "bgcolor" not in attrs:
                hexm = re.match(r"#[0-9a-fA-F]{3,6}\b", bg[0].strip())
                if hexm:
                    src = set_attr(src, "bgcolor", hexm.group(0))
            w = merged.get("width")
            if lname == "img" and w and "width" not in attrs:
                pxm = re.match(r"^(\d+)px$", w[0].strip())
                if pxm:
                    src = set_attr(src, "width", pxm.group(1))
        touched += 1
        return src

    # Pass 2: rewrite start tags outside comments and raw blocks.
    out = []
    pieces = re.split(r"(<!--.*?-->|<(?:style|script)\b.*?</(?:style|script)\s*>)", html, flags=re.S | re.I)
    for idx, piece in enumerate(pieces):
        out.append(piece if idx % 2 else START_TAG_RE.sub(handle_tag, piece))
    return "".join(out), touched, kept_notes


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("input")
    p.add_argument("-o", "--output", help="write here (default: stdout)")
    p.add_argument("--all", action="store_true", help="process every <style> block, not just data-inline ones")
    p.add_argument("--no-attrs", action="store_true", help="don't add bgcolor/width attributes")
    a = p.parse_args(argv)
    with open(a.input, encoding="utf-8") as f:
        html = f.read()
    result, touched, kept = inline(html, process_all=a.all, add_attrs=not a.no_attrs)
    if a.output:
        with open(a.output, "w", encoding="utf-8") as f:
            f.write(result)
    else:
        sys.stdout.write(result)
    print("inline_css: styled %d element(s)" % touched, file=sys.stderr)
    for k in kept:
        print("inline_css: kept non-inlinable selector(s) in <style>: %s" % k, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
