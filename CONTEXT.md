# webook_server

Light weight OPDS and web server that serves a directory of ebooks and converts
ebook formats on the fly.

## Language

**Browser view**:
An HTML listing of files shown to a web browser client; the directory browse,
search results and recent results pages.
_Avoid_: web UI, HTML page

**Converter page**:
The HTML page at `/convert/<path>` for a single file, listing its download
conversion options.
_Avoid_: conversion page, convert dialog

**Download conversion option**:
One link on the converter page that requests a file through a `/<format>/<path>`
route and downloads it, either unconverted or converted to that format.

**Raw**:
The unconverted download served by the `/file/<path>` route.
_Avoid_: Original, download

**Original**:
The download conversion option whose route matches the file's own format
(e.g. `/fb2/` for a `.fb2` file). It serves the same bytes as Raw.
_Avoid_: Raw, unconverted

**KEPUB**:
Kobo's enhanced EPUB: an epub zip whose XHTML paragraphs and headings are
wrapped in `kobo.N` spans, downloaded as `<name>.kepub.epub`. Converted from
EPUB only.

**OPDS client**:
A client that reads the Atom/OPDS XML catalog, such as KOReader or FBReader, as
opposed to a web browser.
_Avoid_: reader
