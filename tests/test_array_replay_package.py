import json, unittest
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent / "deeptutor" / "visualizers" / "array_replay"
MAN = json.loads((PKG / "visualizer.json").read_text(encoding="utf-8"))
EX = json.loads((PKG / "example.json").read_text(encoding="utf-8"))


class ArrayReplayPackage(unittest.TestCase):
    def test_example_valid_and_embedded_in_prompt(self):
        import jsonschema
        jsonschema.validate(EX, MAN["payload_schema"])
        self.assertIn(json.dumps(EX, ensure_ascii=False), MAN["prompt"])

    def test_schema_rejects_bad_payloads(self):
        import jsonschema
        for bad in ({**EX, "array": [1]}, {**EX, "steps": []}, {**EX, "extra": 1},
                    {**EX, "steps": [{"note": "n", "swap": [0]}]}, {**EX, "steps": [{"swap": [0, 1]}]}):
            with self.assertRaises(jsonschema.ValidationError):
                jsonschema.validate(bad, MAN["payload_schema"])

    def test_no_ask_tutor_no_network_no_innerhtml(self):
        js = (PKG / "renderer.js").read_text(encoding="utf-8")
        for banned in ("visualization:prompt", "innerHTML", "fetch(", "http://", "https://"):
            self.assertNotIn(banned, js)
        self.assertIn("IntersectionObserver", js)


if __name__ == "__main__":
    unittest.main()
