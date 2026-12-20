Implement the design settled on hash:96d5fd8f (EPUB to KEPUB conversion support) in a fresh session.

Scope (v1, EPUB input only):
1. Vendor adapted `epub2kepub.py` at repo root (copy from /media/8TB_wd/local/code/kepub_tools/epub2kepub.py, MIT). Changes for upstream sync:
   - `kobo_convert_file(filename, destdir=None, outbookname=None)` - write exactly to `outbookname` when given.
   - Unsupported extension raises `ValueError` instead of print + return None.
   - Report the diff back to the user for upstream kepub_tools sync.
2. `ebook_conversion.convert()` format dispatch: target filename ending `.kepub.epub` -> call `kobo_convert_file`; calibre for everything else.
3. `CONVERT_ROUTES` in webook_opds_server.py: add `('kepub', 'Kobo (kepub.epub) convert')` right after `('epub', 'EPUB convert')`.
4. `/kepub` route in `opds_root()` dispatch -> `opds_browse`.
5. `opds_browse`: reuse existing fixed-path temp flow (`config['temp_dir']`, delete-before-convert, leave after serving). Output temp name `fixme_generate_filename.kepub.epub` via outbookname; download filename `<base>.kepub.epub` (suffix map, not just `.` + operation). Content-Type stays application/epub+zip (guess_mimetype already yields it).
6. Converter page: show the kepub option only for .epub/.epub2/.epub3 inputs.
7. 404 for non-EPUB input, already-kepub input (`/kepub/<book>.kepub.epub`), and converter failure. Do NOT convert an already-kepub file again (double kobo.N spans).
8. No OPDS entry change; no config flag.
9. Manual curl smoke test + README notes (converter page, /kepub/<book>.epub, non-epub 404).