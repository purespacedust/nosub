import json
import shutil
import struct
import tempfile
import unittest
from datetime import date, timedelta
from email import policy
from email.parser import BytesParser
from pathlib import Path
from unittest.mock import patch

from scripts import build, telegram


class NosubTests(unittest.TestCase):
    def test_daily_editions_do_not_repeat_within_a_full_cycle(self):
        count = len(build.PRODUCTS) * len(build.JOKES)
        editions = [build.edition_for(build.START + timedelta(days=index))
                    for index in range(count)]
        self.assertEqual(len({entry["headline"] for entry in editions}), count)
        self.assertEqual(editions[0], build.edition_for(build.START))
        self.assertEqual(tuple(entry["launch_post"] for entry in editions[:30]), build.LAUNCH_POSTS)
        self.assertEqual(editions[30]["launch_post"], editions[0]["launch_post"])

    def test_build_produces_a_png_and_preserves_original_logo_bytes(self):
        source = build.ROOT / "site"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copytree(source, root / "site")
            assets = root / "site" / "assets"
            for candidate in assets.glob("logo.*"):
                candidate.unlink()
            original = b'<svg xmlns="http://www.w3.org/2000/svg" width="1" height="1"/>'
            (assets / "logo.svg").write_bytes(original)
            with patch.object(build, "ROOT", root):
                build.build(date(2026, 12, 1))
            output = root / "dist"
            edition = json.loads((output / "daily" / "edition.json").read_text())
            self.assertEqual(edition["date"], "2026-12-01")
            self.assertEqual((output / edition["logo"]).read_bytes(), original)
            image = (output / edition["image"]).read_bytes()
            self.assertEqual(image[:8], b"\x89PNG\r\n\x1a\n")
            self.assertEqual(struct.unpack(">II", image[16:24]), (1200, 630))
            self.assertTrue((output / "index.html").is_file())

    def test_telegram_photo_request_encodes_the_channel_caption_and_image(self):
        request = telegram.build_request("123:dummy", "@channel", "Daily joke", b"test image")
        self.assertEqual(request.get_method(), "POST")
        self.assertEqual(request.host, "api.telegram.org")
        message = BytesParser(policy=policy.default).parsebytes(
            b"Content-Type: " + request.get_header("Content-type").encode()
            + b"\r\n\r\n" + request.data
        )
        self.assertEqual(
            {part.get_param("name", header="content-disposition"): part.get_payload(decode=True)
             for part in message.iter_parts()},
            {"chat_id": b"@channel", "caption": b"Daily joke", "photo": b"test image"},
        )
