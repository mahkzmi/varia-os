import unittest

from natasha.api.llm_json import parse_llm_json


class ParseLlmJsonTests(unittest.TestCase):
    def test_plain_json_object(self):
        self.assertEqual(parse_llm_json('{"summary":"ok","sections":[]}'), {"summary": "ok", "sections": []})

    def test_markdown_fenced_json(self):
        self.assertEqual(parse_llm_json('\\x60\\x60\\x60json\\n{"summary":"ok"}\\n\\x60\\x60\\x60'), {"summary": "ok"})

    def test_preface_and_trailing_text(self):
        self.assertEqual(parse_llm_json('Here is the result:\\n{"summary":"ok"}\\nDone.'), {"summary": "ok"})

    def test_content_blocks(self):
        self.assertEqual(parse_llm_json([{"type":"text","text":'{"summary":'}, {"type":"text","text":'"ok"}'}]), {"summary": "ok"})

    def test_braces_inside_string(self):
        self.assertEqual(parse_llm_json('{"summary":"contains { brace }"}'), {"summary": "contains { brace }"})

    def test_empty_or_invalid_response_fails(self):
        for raw in ("", "not json", None, "[]"):
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):
                    parse_llm_json(raw)


if __name__ == "__main__":
    unittest.main()
