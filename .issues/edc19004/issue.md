KEPUB conversion v1 (hash:96d5fd8f, EPUB to KEPUB conversion support) deliberately leaves OPDS output untouched: opds_book_entry() still hardcodes Raw/Original/EPUB/MOBI/TXT, so no kepub acquisition link is advertised to OPDS clients (KOReader etc.).

Follow-up: once OPDS entries are generated from the shared CONVERT_ROUTES list - the open idea tracked as hash:c124f44a (Generate OPDS book entries from shared CONVERT_ROUTES list) - the new ('kepub', 'Kobo (kepub.epub) convert') entry should be advertised to OPDS clients too, with the kepub link only on EPUB-family inputs. Requires OPDS client testing.

Related: hash:fc3d030a (Converter page lists duplicate raw/original links; align OPDS routes).