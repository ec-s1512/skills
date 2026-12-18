#!/usr/bin/env python3
"""生成したプランナー PDF のページ・リンク・しおり・フォントを検査する。"""
import sys

from pypdf import PdfReader
from pypdf.generic import IndirectObject


def deref(o):
    return o.get_object() if isinstance(o, IndirectObject) else o


def dest_ok(dest, names, page_ids):
    dest = deref(dest)
    if isinstance(dest, str):
        return str(dest) in names
    try:
        ref = dest[0]
    except (TypeError, IndexError, KeyError):
        return False
    return isinstance(ref, IndirectObject) and ref.idnum in page_ids


def count_outline(items):
    return sum(count_outline(i) if isinstance(i, list) else 1 for i in items)


def font_info(font):
    font = deref(font)
    desc = font.get("/FontDescriptor")
    if "/DescendantFonts" in font:
        desc = deref(deref(font["/DescendantFonts"])[0]).get("/FontDescriptor")
    desc = deref(desc) if desc is not None else {}
    embedded = any(k in desc for k in ("/FontFile", "/FontFile2", "/FontFile3"))
    return str(font.get("/BaseFont")), embedded


def check(path):
    r = PdfReader(path)
    names = set(r.named_destinations.keys())
    page_ids = {p.indirect_reference.idnum for p in r.pages}
    internal = external = bad = 0
    bad_pages = set()
    sizes, fonts = set(), set()
    for no, page in enumerate(r.pages, 1):
        box = page.mediabox
        sizes.add((round(float(box.width), 1), round(float(box.height), 1)))
        res = deref(page.get("/Resources")) or {}
        for f in (deref(res.get("/Font")) or {}).values():
            fonts.add(font_info(f))
        for a in deref(page.get("/Annots")) or []:
            a = deref(a)
            if a.get("/Subtype") != "/Link":
                continue
            action = deref(a.get("/A"))
            if action is not None and action.get("/S") == "/URI":
                external += 1
                continue
            dest = a.get("/Dest") if action is None else action.get("/D")
            internal += 1
            if not dest_ok(dest, names, page_ids):
                bad += 1
                bad_pages.add(no)

    print(f"== {path}")
    print(f"pages: {len(r.pages)}  sizes(pt): {sorted(sizes)}")
    print(f"links: internal={internal} external={external} unresolved={bad}")
    if bad_pages:
        print(f"  unresolved on pages: {sorted(bad_pages)[:20]}")
    print(f"outline entries: {count_outline(r.outline)}")
    for name, emb in sorted(fonts):
        print(f"font: {name} {'embedded' if emb else 'NOT embedded'}")
    return bad == 0 and len(r.pages) > 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("usage: check_pdf.py FILE.pdf [...]")
    sys.exit(0 if all([check(p) for p in sys.argv[1:]]) else 1)
