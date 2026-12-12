import json, unittest
from pathlib import Path
from jsonschema import ValidationError, validate

PKG = Path(__file__).resolve().parent.parent / "deeptutor" / "visualizers" / "flow_replay"


class FlowReplayPackageTests(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads((PKG / "visualizer.json").read_text(encoding="utf-8"))
        self.schema = self.manifest["payload_schema"]

    def test_example_valid(self):
        validate(json.loads((PKG / "example.json").read_text(encoding="utf-8")), self.schema)

    def test_schema_rejects(self):
        ok = json.loads((PKG / "example.json").read_text(encoding="utf-8"))
        with self.assertRaises(ValidationError):
            validate({**ok, "nodes": ok["nodes"][:1]}, self.schema)
        with self.assertRaises(ValidationError):
            validate({**ok, "la": 1}, self.schema)
        with self.assertRaises(ValidationError):
            validate({**ok, "nodes": [{**ok["nodes"][0], "kind": "lạ"}, *ok["nodes"][1:]]}, self.schema)

    def test_prompt_carries_requirements(self):
        p = self.manifest["prompt"]
        for s in ["warn", "động từ", "cạnh quay lại", "không bịa", "không dùng số hay ví dụ của nó"]:
            self.assertIn(s, p)

    def test_prompt_example_is_example_json_and_unrelated_to_softmax(self):
        p = self.manifest["prompt"]
        embedded, _ = json.JSONDecoder().raw_decode(p, p.index("{", p.index("Ví dụ đầy đủ")))
        self.assertEqual(embedded, json.loads((PKG / "example.json").read_text(encoding="utf-8")))
        validate(embedded, self.schema)
        self.assertIn("warn", [n.get("kind") for n in embedded["nodes"]])
        # ví dụ mẫu từng làm mô hình chép số softmax vào hình của bài khác
        for s in ["softmax", "1000", "1001", "1002", "0.135", "0.368", "0.665", "0.245", "exp"]:
            self.assertNotIn(s, p.lower())

    def test_no_ask_tutor(self):
        self.assertNotIn("deeptutor:visualization:prompt", (PKG / "renderer.js").read_text(encoding="utf-8"))

    def test_autoplay_on_view(self):
        js = (PKG / "renderer.js").read_text(encoding="utf-8")
        self.assertIn("IntersectionObserver", js)
        self.assertIn(".play(", js)


if __name__ == "__main__":
    unittest.main()
