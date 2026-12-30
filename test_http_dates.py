import unittest
from email.utils import parsedate_tz

import webook_opds_server as server


class HeaderDateTests(unittest.TestCase):
    def test_last_modified_uses_english_http_date_in_gmt(self):
        original = server.time.time
        try:
            server.time.time = lambda: 0
            value = server.current_timestamp_for_header()
        finally:
            server.time.time = original
        self.assertEqual(value, "Thu, 01 Jan 1970 00:00:00 GMT")
        self.assertEqual(parsedate_tz(value)[-1], 0)


if __name__ == '__main__':
    unittest.main()
