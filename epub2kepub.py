#!/usr/bin/env python
from __future__ import print_function

# Convert regular epubs to kobo kepub using Python stdlib only (py2/py3).
# HTML manipulations from koboish,
# http://dsandrei.blogspot.fr/2012/07/koboish-ebooks.html
#
# Vendored from kepub_tools/epub2kepub.py (MIT License, Copyright (c) 2026 clach04).
# Adaptations for webook_server (to be reported/synced upstream to kepub_tools):
#   * kobo_convert_file(filename, destdir=None, outbookname=None) - when
#     outbookname is given, write exactly to that path (destdir is optional).
#   * unsupported input extension raises ValueError instead of print + return
#     None (the CLI __main__ still prints the message and carries on).

import logging
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

XHTML_NS = "http://www.w3.org/1999/xhtml"
TAG_RE = re.compile(r"^(p|h[1-6])$")

# Preserve default XHTML namespace on output instead of ns0:
ET.register_namespace("", XHTML_NS)

log = logging.getLogger(__name__)
logging.basicConfig()


def _local_name(tag):
    if tag.startswith("{"):
        return tag.split("}", 1)[1]
    return tag


def _find_body(root):
    if _local_name(root.tag) == "body":
        return root
    for elem in root.iter():
        if _local_name(elem.tag) == "body":
            return elem
    return None


def _iter_targets_with_parents(root):
    """Yield (parent, elem) for p and h1-h6 elements under body in document order."""
    body = _find_body(root)
    if body is None:
        return

    stack = [(None, body)]
    while stack:
        parent, elem = stack.pop()
        if elem is not body and TAG_RE.match(_local_name(elem.tag)):
            yield parent, elem
        children = list(elem)
        for child in reversed(children):
            stack.append((elem, child))


def alter_tree(root):
    counter = 1
    for _, elem in _iter_targets_with_parents(root):
        ns = ""
        if elem.tag.startswith("{"):
            ns = elem.tag[1:].split("}", 1)[0]
        span_tag = "{%s}span" % ns if ns else "span"

        span = ET.Element(span_tag, {"id": "kobo.%d.1" % counter})
        counter += 1

        # Move elem's children and inner text into <span id="kobo.N.1">...</span>
        span.text = elem.text
        elem.text = None
        for child in list(elem):
            elem.remove(child)
            span.append(child)
        elem.append(span)


def kobo_convert_file(filename, destdir=None, outbookname=None):
    filename_lower = filename.lower()
    if not filename_lower.endswith(".epub") and not filename_lower.endswith(".epub2") and not filename_lower.endswith(".epub3"):
        raise ValueError("%s Doesn't end with .epub" % filename)

    if not outbookname:
        if destdir:
            outbookname = os.path.join(
                destdir, os.path.basename(filename[:-5]) + ".kepub.epub"
            )
        else:
            outbookname = filename[:-5] + ".kepub.epub"

    inf = zipfile.ZipFile(filename, "r")
    ozf = zipfile.ZipFile(outbookname, "w")

    compresslevel = 9  # Assume API will ignore this for stored files
    #compresslevel = 22
    try:
        for name in inf.namelist():
            compression = zipfile.ZIP_STORED  # play it safe... mimetype MUST be stored, as-is. I want to leave images (jpeg, jpg, png, etc.) stored too.
            filename_lower = name.lower()  # TODO consider getting extension
            # TODO consider compressing xml
            if filename_lower.endswith(".css"):
                compression = zipfile.ZIP_DEFLATED
            if filename_lower.endswith(".ncx"):
                compression = zipfile.ZIP_DEFLATED
            if filename_lower.endswith(".opf"):
                compression = zipfile.ZIP_DEFLATED
            if name.endswith(".html") or name.endswith(".xhtml"):
                compression = zipfile.ZIP_DEFLATED
                data = inf.read(name)
                try:
                    root = ET.fromstring(data)
                    alter_tree(root)
                    out_data = ET.tostring(root, encoding="utf-8", method="xml")
                    if not out_data.startswith(b"<?xml"):
                        out_data = b'<?xml version="1.0" encoding="utf-8"?>\n' + out_data
                    ozf.writestr(name, out_data, compress_type=compression, compresslevel=compresslevel)
                except ET.ParseError:
                    #log.warn('XML parse error, input (and output) file malformed, writting as-is')  # TODO more details
                    log.warning('XML parse error, input (and output) file malformed, writting as-is: %r', (name[:30], data[:30]))  # NOTE truncated but not made clear truncated in log
                    # Fallback if a file isn't well-formed XML (e.g., HTML5 fragments)
                    ozf.writestr(name, data, compress_type=compression, compresslevel=compresslevel)
            else:
                ozf.writestr(name, inf.read(name), compress_type=compression, compresslevel=compresslevel)
    finally:
        inf.close()
        ozf.close()

    print("Converted %s to %s" % (filename, outbookname))
    return outbookname


if __name__ == "__main__":
    if len(sys.argv) <= 1:
        print(
            "Usage: %s a.epub [b.epub c.epub ...] [destdir]"
            % os.path.basename(sys.argv[0])
        )
        sys.exit(1)

    files = sys.argv[1:]
    destdir = None

    if os.path.isdir(files[-1]):
        destdir = files[-1]
        files = files[:-1]
        print("Koboizing to directory %s" % destdir)

    for arg in files:
        try:
            kobo_convert_file(arg, destdir)
        except ValueError as info:
            # CLI keeps the old print-and-continue behaviour; library callers get ValueError
            print(info)
