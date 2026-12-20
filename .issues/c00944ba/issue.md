Found 2026-12-20 while smoke-testing KEPUB v1 (hash:a00f6139, Implement EPUB to KEPUB conversion v1). Pre-existing, route-independent, not caused by the kepub change.

Repro: request a path that exists neither as a file nor as a directory, under any browse route:

    curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:PORT/file/nope.epub    # 500
    curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:PORT/epub/nope.epub    # 500
    curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:PORT/kepub/nope.epub   # 500
    curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:PORT/mobi/nope.epub    # 500

Traceback (werkzeug serving log, 2026-12-19 23:55):

    File "webook_opds_server.py", line 1076, in opds_browse
        files = os.listdir(os_path)
    FileNotFoundError: [Errno 2] No such file or directory: '/tmp/webook_test/books/nope.epub'

Cause: in opds_browse() (webook_opds_server.py around line 946-962) os_path is only checked with os.path.isfile() (line 951) and os.path.isdir() (line 946). A missing path fails both, falls through to the directory-browse branch, and os.listdir(os_path) raises - one call site for browser clients (line 1030), one for OPDS clients (line 1076). Any WSGI server that does not catch it turns it into a 500 (werkzeug logs "Error on request").

Expected: 404 for a path that does not exist (not_found(environ, start_response) already exists in the file at line 200 and is used by the other rejection paths).

Adjacent but separate: hash:7424275d (Proper 500 error response path for conversion failures) covers a converter failure currently returning 404 - the inverse direction. Both touch the same error-handling area; whichever is done first should settle the status-code convention (404 = client-side / missing, 500 = server-side failure) for both.

Suggested fix shape (not implemented): after computing os_path, `if not os.path.exists(os_path): return not_found(environ, start_response)` before the isfile/isdir branches. Watch symlinks / permission-denied paths when doing so (os.path.exists returns False for a broken symlink and for a path whose parent is not readable).