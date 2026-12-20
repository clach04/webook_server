Top priority per user (2026-12-20): ranked above the error-path work (hash:7424275d, proper 500 error response path) and the OPDS/CONVERT_ROUTES refactor (hash:c124f44a, hash:edc19004) - both of which are still wanted, just after this.

State today: the repo has NO automated tests. KEPUB v1 (hash:a00f6139) was verified only by a throwaway manual curl script (/tmp/webook_test/smoke_final.sh, 14 checks) against a synthetic epub. The script lives in /tmp and is not reproducible.

OVERLAP: hash:2ae6b3e3 (Testing: expand beyond kepub to all conversion routes) covers the same ground - adding automated tests and expanding coverage past kepub. This issue is the harness + framework; that one is the coverage expansion. They are the same work; hash:2ae6b3e3 is left open for the user to decide (fold/close or keep as the coverage sub-issue). Do not close it unilaterally.

What was learned while testing KEPUB v1 (2026-12-20), to make the harness cheap:

1. No live server needed. webook_opds_server.opds_root(environ, start_response) is a plain WSGI callable (used directly by wsgiref/cheroot/cherrypy/werkzeug in main()). Call it in-process with a hand-built environ dict (PATH_INFO, SERVER_PROTOCOL='HTTP/1.1', HTTP_ACCEPT='text/html' for browser, '*/*' or absent for OPDS, HTTP_USER_AGENT) and capture start_response status + headers. No socket, no port, no browser, no process cleanup.

2. Config is a module global. webook_opds_server.config is a dict (ebook_dir, temp_dir, self_url_path) populated by webook_core.load_config() in main(). A test can set webook_opds_server.config = {'ebook_dir': tmpdir, 'temp_dir': tmpdir2, 'self_url_path': 'http://localhost'} directly and restore it in tearDown. opds_root() raises KeyError if self_url_path is missing.

3. Keep calibre out of the test process. `import ebook_conversion` tries calibre (/usr/lib/calibre) and falls back to the ebook-convert exe; on this machine it prints "No write acces to /home/pi/.config/calibre using a temporary dir instead" and is slow. Set USE_CALIBRE_EBOOK_CONVERT_EXE=true plus CALIBRE_EBOOK_CONVERT_EXE to a stub for hermetic tests. The kepub path never touches calibre (ebook_conversion.convert() dispatches on a .kepub.epub target to epub2kepub.kobo_convert_file).

4. Epub fixture: build in-process with zipfile - mimetype (ZIP_STORED, first entry), META-INF/container.xml, OEBPS/content.opf, OEBPS/ch1.xhtml with an h1 and two p elements. That shape produced kobo.1.1 / kobo.2.1 / kobo.3.1.

5. py2 and py3. webook_opds_server carries an is_py3 branch (Content-Disposition must be str on py2 for wsgiref); README claims Python 2.6+ and 3.x. epub2kepub.py is stdlib-only py2/py3.

6. Baseline checks from the manual script, worth encoding first: converter page links for .epub / .txt / .kepub.epub (kepub option only for EPUB-family inputs; .kepub.epub gets Original on /file/ and no kepub link), /kepub/<book>.epub download filename <book>.kepub.epub + Content-Type application/epub+zip + kobo.N spans + mimetype stored first, temp file fixme_generate_filename.kepub.epub in temp_dir, 404 for non-EPUB input and for already-kepub input, OPDS /file/ output containing no kepub route link.

7. Suggested extra check: vendored-copy drift. epub2kepub.py is a vendored adapted copy of kepub_tools/epub2kepub.py (upstream commit 92c8e43 is the current sync point; hash:006b5f56). The adaptations were lost once mid-session on 2026-12-20 and restored from /media/8TB_wd/local/code/kepub_tools/patch.diff - a test asserting the vendored file still differs from upstream only in the header comment (or pinning the upstream commit in a test constant) would catch the next overwrite.

8. Layout: tests/ with unittest (the repo has none today). The manual curl script can stay as README documentation only.

Out of scope for this issue: fixing the bugs the suite finds - file those as separate issues.