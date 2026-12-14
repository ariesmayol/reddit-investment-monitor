import json
import unittest
from pathlib import Path
from unittest.mock import patch

import requests
from jinja2 import Environment, FileSystemLoader

from insights.llm import commentary
from insights.locale_ja import translate as japanese


def fixture():
    return dict(sizes=(12, 20), warning="partial coverage", cards=[
        dict(title=name, columns=["label"], rows=[([name], "private-link")])
        for name in ["attention", "communities", "narratives", "private-candidate"]
    ])


@patch("insights.llm.requests.Session.post")
class Briefing(unittest.TestCase):
    def setUp(self):
        self.env = dict(LLM_ENABLED="true", LLM_BASE_URL="https://provider.example/v1/",
                        LLM_MODEL="example", LLM_API_KEY="test-only-value")

    def test_disabled_and_demo(self, post):
        self.assertEqual(commentary(fixture(), env={})["state"], "off")
        self.assertEqual(commentary(fixture(), demo=True, env=self.env)["state"], "demo")
        post.assert_not_called()

    def test_config(self, post):
        for key, value in [("LLM_BASE_URL", "http://provider.example/v1"),
                           ("LLM_BASE_URL", "https://host/v1?key=x"),
                           ("LLM_MAX_TOKENS", "3000"), ("LLM_LANGUAGE", "de"),
                           ("LLM_MODULES", "all"), ("LLM_MODEL", ""), ("LLM_API_KEY", "")]:
            self.assertEqual(commentary(fixture(), env={**self.env, key: value})["state"], "config")
        post.assert_not_called()

    def test_selected_aggregates_and_escaping(self, post):
        post.return_value.status_code = 200
        post.return_value.json.return_value = dict(
            choices=[dict(message=dict(content="<b>Test</b>"), finish_reason="length")],
            usage=dict(total_tokens=92))
        result = commentary(fixture(), env={**self.env, "LLM_MODULES": "themes"})
        post.assert_called_once()
        self.assertEqual(post.call_args.args[0], "https://provider.example/v1/chat/completions")
        args = post.call_args.kwargs
        self.assertFalse(args["allow_redirects"])
        self.assertEqual(args["json"]["max_tokens"], 600)
        body = json.loads(args["json"]["messages"][1]["content"])
        self.assertEqual([x["title"] for x in body["tables"]], ["narratives"])
        self.assertNotIn("private-", str(body))
        self.assertEqual(result["tokens"], 92)
        self.assertTrue(result["truncated"])
        html = Environment(loader=FileSystemLoader(Path("insights")), autoescape=True).get_template(
            "llm.html").render(briefing=result, zh=True)
        self.assertIn("&lt;b&gt;Test&lt;/b&gt;", html)
        self.assertNotIn(self.env["LLM_API_KEY"], html)

    def test_japanese_brief_language(self, post):
        post.return_value.status_code = 200
        post.return_value.json.return_value = dict(
            choices=[dict(message=dict(content="<b>要点</b>"), finish_reason="stop")],
            usage=dict(total_tokens=45))
        result = commentary(fixture(), env={**self.env, "LLM_LANGUAGE": "ja", "LLM_MODULES": "brief"})
        self.assertIn("in Japanese.", post.call_args.kwargs["json"]["messages"][0]["content"])
        html = Environment(loader=FileSystemLoader(Path("insights")), autoescape=True).get_template(
            "llm.html").render(briefing=result, zh=False, ja=True, t=japanese)
        self.assertIn("AI調査メモ", html)
        self.assertIn("&lt;b&gt;要点&lt;/b&gt;", html)
        self.assertNotIn(self.env["LLM_API_KEY"], html)

    def test_failure_keeps_report(self, post):
        post.side_effect = requests.Timeout("secret")
        self.assertEqual(commentary(fixture(), env=self.env), {"state": "error"})
        post.side_effect = None
        post.return_value.status_code = 200
        post.return_value.json.return_value = {"choices": []}
        self.assertEqual(commentary(fixture(), env=self.env), {"state": "error"})

    def test_loopback_and_empty(self, post):
        env = {**self.env, "LLM_BASE_URL": "http://localhost:11434/v1", "LLM_API_KEY": ""}
        data = fixture()
        for card in data["cards"]:
            card["rows"] = []
        self.assertEqual(commentary(data, env=env)["state"], "empty")
        post.assert_not_called()
        post.return_value.status_code = 503
        self.assertEqual(commentary(fixture(), env=env)["state"], "error")
        self.assertEqual(post.call_args.kwargs["headers"], {})

    def test_local_only_stops_remote_request(self, post):
        for mode in ("true", "typo"):
            self.assertEqual(commentary(fixture(), env={**self.env, "LLM_LOCAL_ONLY": mode}),
                             {"state": "config"})
        post.assert_not_called()

    def test_local_only_omits_inherited_key_and_proxies(self, post):
        env = {**self.env, "LLM_LOCAL_ONLY": "true", "LLM_BASE_URL": "http://127.0.0.1:11434/v1"}
        with patch("insights.llm.requests.Session") as session:
            client = session.return_value.__enter__.return_value
            client.post.return_value.status_code = 302
            self.assertEqual(commentary(fixture(), env=env), {"state": "error"})
            self.assertFalse(client.trust_env)
            self.assertFalse(client.post.call_args.kwargs["allow_redirects"])
            self.assertEqual(client.post.call_args.kwargs["headers"], {})
            self.assertNotIn(self.env["LLM_API_KEY"], str(client.post.call_args))
