import unittest
from unittest.mock import patch

from backend import bili

# The launcher normally imports app from inside backend/, with ./static present.
with patch.dict("sys.modules", bili=bili), patch("fastapi.staticfiles.StaticFiles"):
    from backend.app import download_srt, extract, proxy_image


class MediaTests(unittest.TestCase):
    def test_download_rejects_an_empty_srt_after_invalid_rows_are_skipped(self):
        info = {"bvid": "BV1234567890", "aid": 1, "cid": 2}
        player = {"subtitle": {"subtitles": [{"subtitle_url": "fixture"}]}}
        with (
            patch.object(bili, "extract_with_tracks", return_value=info),
            patch.object(bili, "fetch_player_info", return_value=player),
            patch.object(bili, "fetch_subtitle_json", return_value={"body": [{"content": "text", "to": "bad"}]}),
        ):
            self.assertEqual(download_srt("fixture").status_code, 422)

    def test_discarded_cues_do_not_change_duration_validation(self):
        rows = [{"from": 0, "to": 10, "content": "valid"},
                {"from": 30, "to": 20, "content": "reversed"},
                {"from": "bad", "to": 100, "content": "invalid start"},
                {"from": 1, "to": 999, "content": " "}]
        self.assertEqual(bili.subtitle_max_to_seconds({"body": rows}), 10)
        self.assertEqual(bili.subtitle_max_to_seconds({"body": rows[1:]}), 0)

    def test_damaged_cues_do_not_lose_the_valid_remainder(self):
        body = [None, "bad", {"content": 42}, {"from": -1, "to": 0, "content": "no timing"},
                {"from": 4, "to": 2, "content": "reversed"}]
        for invalid in (None, "NaN", "inf", 1e308, 10 ** 500, False, {}, []):
            body.append({"from": 0, "to": invalid, "content": "text"})
        body.extend([{"to": "3.25", "content": "首段"}, {"from": "3.5", "to": 5, "content": "末段"}])
        data = {"body": body}
        self.assertEqual(bili.subtitle_max_to_seconds(data), 5)
        self.assertTrue(bili.subtitle_json_to_text(data).startswith("no timing\nreversed"))
        self.assertEqual(bili.subtitle_json_to_srt(data), (
            "1\n00:00:00,000 --> 00:00:03,250\n首段\n\n"
            "2\n00:00:03,500 --> 00:00:05,000\n末段\n"
        ))
        for data in (None, {}, {"body": None}, {"body": "invalid"}):
            self.assertEqual(bili.subtitle_json_to_text(data), "")
            self.assertEqual(bili.subtitle_json_to_srt(data), "")
            self.assertEqual(bili.subtitle_max_to_seconds(data), 0)

    def test_srt_keeps_multiline_text_in_the_same_cue(self):
        data = {"body": [
            {"from": 0.125, "to": 1.8, "content": "第一行\r\n \r\n第二行\n\n第三行"},
            {"from": 1.9, "to": 2.5, "content": "下一段"},
        ]}
        self.assertEqual(bili.subtitle_json_to_srt(data), (
            "1\n00:00:00,125 --> 00:00:01,800\n第一行\n第二行\n第三行\n\n"
            "2\n00:00:01,900 --> 00:00:02,500\n下一段\n"
        ))

    def test_public_media_requests_do_not_include_the_login_cookie(self):
        with patch.object(bili, "get_cookie_value", return_value="synthetic"), patch("requests.get") as get:
            get.return_value.headers = {"content-type": "image/png"}
            get.return_value.content = b"image"
            get.return_value.json.return_value = {"body": []}
            proxy_image("https://i0.hdslb.com/bfs/face/example.png")
            bili.fetch_subtitle_json("BV1234567890", "https://subtitle.hdslb.com/bfs/subtitle/example.json")
            self.assertEqual(get.call_count, 2)
            for request in get.call_args_list:
                headers = request.kwargs["headers"]
                self.assertNotIn("Cookie", headers)
                self.assertIn("Referer", headers)
            self.assertEqual(bili.make_headers()["Cookie"], "synthetic")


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
