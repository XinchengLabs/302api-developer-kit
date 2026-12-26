"""Offline tests for the public tools. All counts and responses are synthetic."""
from contextlib import redirect_stdout
from io import StringIO
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import doctor
from token_usage import aggregate, summarize


class UsageTests(unittest.TestCase):
    def test_sample(self):
        with Path(__file__).with_name("sample-usage.jsonl").open(encoding="utf-8") as f:
            report = aggregate(f, True)
        self.assertEqual(report["total"], dict(requests=3, input=220, cache_read=120,
                                               cache_write=10, output=45, total=265))
        self.assertEqual(report["models"]["demo-chat"]["total"], 190)
        self.assertEqual(report["models"]["demo-claude"]["input"], 70)

    def test_optional_sdk_fields(self):
        usage = dict(prompt_tokens=10, completion_tokens=4, prompt_tokens_details=None,
                     completion_tokens_details=dict(reasoning_tokens=3, audio_tokens=None))
        model, row = summarize(dict(model="chat", usage=usage))
        self.assertEqual((model, row["total"]), ("chat", 14))

    def test_protocol_matters(self):
        usage = dict(input_tokens=8, output_tokens=2, cache_read_input_tokens=3)
        record = dict(model_id="demo", usage=usage)
        with self.assertRaises(ValueError):
            summarize(record)
        for fmt, expected in [("anthropic", 13), ("openai-responses", 10)]:
            self.assertEqual(summarize(dict(record, usage_format=fmt))[1]["total"], expected)

    def test_invalid_counters(self):
        for fields in [dict(prompt_tokens=-1), dict(completion_tokens=False), dict(prompt_tokens=None),
                       dict(total_tokens=40), dict(prompt_tokens_details=dict(cached_tokens=12))]:
            usage = dict(prompt_tokens=3, completion_tokens=1)
            usage.update(fields)
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                summarize(dict(model="demo", usage=usage))

    def test_no_partial_report_or_body(self):
        record = dict(model="demo", usage=dict(prompt_tokens=3, completion_tokens=1), content="private")
        text = json.dumps(record)
        self.assertNotIn("private", json.dumps(aggregate(StringIO(text), False)))
        for invalid in ("", "data: [DONE]", text + "\n{}", '{"usage":{}, "usage":{}}',
                        json.dumps(dict(record, object="chat.completion.chunk"))):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                aggregate(StringIO(invalid), True)


class DoctorTests(unittest.TestCase):
    def run_doctor(self, *args):
        out = StringIO()
        with patch.object(sys, "argv", ["doctor.py", "--json", *args]), redirect_stdout(out):
            code = doctor.main()
        return code, json.loads(out.getvalue())

    def test_network_only(self):
        with patch.dict(os.environ, {}, clear=True), patch.object(doctor, "check_key") as key, \
                patch.object(doctor, "request") as http, patch.object(doctor, "check_network", return_value=True) as net:
            code, report = self.run_doctor("--network-only")
        self.assertTrue(report["ok"])
        self.assertEqual(code, 0)
        key.assert_not_called()
        http.assert_not_called()
        net.assert_called_once()

    def test_bad_url(self):
        for url in ("http://example.org/v1", "https://example.org/v1/v1", "https://user@example.org/v1"):
            with patch.dict(os.environ, {"API_302API_BASE_URL": url}), patch.object(doctor, "check_network") as net:
                self.assertEqual(self.run_doctor("--network-only")[0], 1)
                net.assert_not_called()

    def test_no_chat_without_model(self):
        with patch.dict(os.environ, {}, clear=True), patch.object(doctor, "check_key", return_value="dummy"), \
                patch.object(doctor, "check_network", return_value=True), patch.object(doctor, "load_catalog", return_value={}), \
                patch.object(doctor, "request", return_value=(200, {}, b'{"data":[{"id":"demo"}]}', 0)) as http:
            self.assertEqual(self.run_doctor("--chat", "other")[0], 1)
            http.assert_called_once()

    def test_empty_reply_is_not_success(self):
        report = doctor.Report(True)
        with patch.object(doctor, "request", return_value=(200, {}, b'{"choices":[]}', 0)):
            doctor.check_chat(report, doctor.DEFAULT_BASE, "dummy", "demo")
        self.assertFalse(report.checks[-1]["ok"])


if __name__ == "__main__":
    unittest.main()
