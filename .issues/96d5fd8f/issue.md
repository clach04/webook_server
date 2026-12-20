Add EPUB to KEPUB conversion to webook_server (OPDS + browser converter page). Deferred to a fresh session: the browser conversion page just shipped and was only browser-tested, no OPDS regression pass yet; this feature has its own design frontier and test baseline.

Converter available: sibling repo kepub_tools/epub2kepub.py - stdlib-only py2/py3, function kobo_convert_file(filename, destdir) writes <name>.kepub.epub into destdir and returns the output path. Not an installed package: needs import-by-path or vendoring. No kepubify / kepubverto binary on this machine; calibre 4.99.4 ebook-convert is present (no kepub output support).

What webook_server needs:
- a 'kepub' route + CONVERT_ROUTES entry (browser converter page is generated from that list, so it picks it up for free)
- mimetype for kepub in webook_core.ebook_only_mimetypes (Kobo's application/kobo-kepub+zip, or application/epub+zip)
- format dispatch in opds_browse / ebook_conversion: today ebook_conversion.convert() is calibre-only and the temp filename becomes '... .<operation_requested>', which would yield '.kepub' rather than the proper '.kepub.epub'

Design questions to grill in that session:
- does kepub accept only .epub input, or any format (calibre epub pre-convert first)?
- offered on converter page for every file, or only epub inputs?
- advertise in OPDS entries (see c124f44a shared CONVERT_ROUTES list)?
- external tool vs vendored epub2kepub?
