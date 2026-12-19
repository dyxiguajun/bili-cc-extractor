import unittest
from unittest.mock import patch

from backend import bili

# The launcher normally imports app from inside backend/, with ./static present.
with patch.dict("sys.modules", bili=bili), patch("fastapi.staticfiles.StaticFiles"):
    from backend.app import extract


class ExtractLanguageTests(unittest.TestCase):
    def extract_track(self, language, text, index):
        tracks = [{"lan": "zh-CN"}] * index + [{"lan": language, "subtitle_url": "fixture"}]
        view = {"aid": 1, "pages": [{"cid": 2, "duration": 10}]}
        player = {"subtitle": {"subtitles": tracks}}
        subtitle = {"body": [{"from": 0, "to": 10, "content": text}]}
        with (
            patch.object(bili, "fetch_view_info", return_value=view),
            patch.object(bili, "fetch_player_info", return_value=player),
            patch.object(bili, "fetch_subtitle_json", return_value=subtitle),
            patch("time.sleep"),
        ):
            return extract("BV1234567890", track=index)

    def test_first_track_need_not_be_chinese(self):
        for language, text in [("en-US", "Welcome"), ("ai-ja", "こんにちは"), ("fr", "Bonjour")]:
            with self.subTest(language=language):
                self.assertEqual(self.extract_track(language, text, 0)["subtitle_text"], text)

    def test_wrong_language_is_rejected_on_later_tracks(self):
        for language, text in [("ai-zh", "Welcome"), ("en", "你好"), ("ja-JP", "Welcome")]:
            with self.subTest(language=language):
                result = self.extract_track(language, text, 1)
                self.assertIn("该语言轨暂时获取不到", result["subtitle_text"])
                self.assertEqual(result["effective_track"], 1)
