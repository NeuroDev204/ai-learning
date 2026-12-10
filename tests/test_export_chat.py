import json, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import export_chat as ec


def line(role, content):
    return json.dumps({"type": role, "message": {"role": role, "content": content}})


class ExportTests(unittest.TestCase):
    def test_redacts_each_key_pattern(self):
        for s in ["sk-ant-api03-abcDEF_123-xyz", "sk-" + "a" * 24,
                  "AIza" + "B" * 30, "ghp_" + "c" * 25, "gho_" + "d" * 25]:
            out = ec.redact(f"key {s} end")
            self.assertNotIn(s, out)
            self.assertIn("[REDACTED]", out)

    def test_redacts_cloudflare_tunnel_token(self):
        tok = "eyJhIjoi" + "Q" * 120
        for text in [f"cloudflared tunnel --no-autoupdate run --token {tok}", f"token la {tok} nhe"]:
            out = ec.redact(text)
            self.assertNotIn(tok, out)
            self.assertNotIn("Q" * 40, out)

    def test_redacts_cloudflare_api_token(self):
        tok = "cfat_" + "x9" * 22
        self.assertNotIn(tok, ec.redact(f"token day {tok} ban lam di"))

    def test_redacts_email(self):
        self.assertNotIn("a.b@x.vn", ec.redact("mail a.b@x.vn ok"))

    def _export(self, lines):
        with tempfile.TemporaryDirectory() as t:
            j, o = Path(t) / "s.jsonl", Path(t) / "o.md"
            j.write_text("\n".join(lines), encoding="utf-8")
            ec.export(j, o, max_tool_chars=50)
            return o.read_text(encoding="utf-8")

    def test_export_truncates_long_tool_output(self):
        md = self._export([line("user", [{"type": "tool_result", "content": "Z" * 500}])])
        self.assertNotIn("Z" * 100, md)
        self.assertIn("[đã cắt]", md)

    def test_export_skips_unknown_blocks_and_bad_lines(self):
        md = self._export(["not json", line("assistant", [{"type": "weird", "x": 1}, {"type": "text", "text": "xin chào"}])])
        self.assertIn("xin chào", md)

    def test_export_drops_system_reminders_and_thinking(self):
        md = self._export([
            line("user", "hỏi <system-reminder>userEmail me@x.vn</system-reminder> gì đó"),
            line("assistant", [{"type": "thinking", "thinking": "bí mật"}, {"type": "text", "text": "đáp"}]),
        ])
        self.assertNotIn("me@x.vn", md)
        self.assertNotIn("bí mật", md)
        self.assertIn("## Người học", md)
        self.assertIn("## Gia sư", md)

    def test_redacts_more_key_formats_and_home_paths(self):
        for s in ["sk-proj-abc_DEF-123456789012345", "sk-or-v1-" + "a" * 30, "hf_" + "A" * 30,
                  "github_pat_" + "B" * 30, "AKIA" + "C" * 16, "xoxb-123-456-abcdef",
                  "eyJhbGciOi.eyJzdWIiOi.abcDEF123", "Bearer abc.def-123", "ANTHROPIC_API_KEY=short1"]:
            self.assertNotIn(s.split("=")[-1] if "=" in s else s, ec.redact(f"x {s} y"), s)
        self.assertEqual(ec.redact("/home/alice/Documents/x"), "~/Documents/x")

    def test_redacts_before_clipping(self):
        key = "sk-ant-" + "k" * 40
        md = self._export([line("user", [{"type": "tool_result", "content": "a" * 40 + key}])])
        self.assertNotIn("sk-ant", md)
        self.assertNotIn("kkkk", md)

    def test_refuses_to_overwrite_existing_log(self):
        with tempfile.TemporaryDirectory() as t:
            j, o = Path(t) / "s.jsonl", Path(t) / "o.md"
            j.write_text(line("user", "hi"), encoding="utf-8")
            o.write_text("# Nhật ký chat: a/b\n\nreal content\nmore\nlines\n", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                ec.export(j, o)
            o.write_text("# Nhật ký chat: a/b\n\nBài gốc: upstream/phases/a/b/\n", encoding="utf-8")
            ec.export(j, o)  # stub is replaceable
            self.assertIn("hi", o.read_text(encoding="utf-8"))

    def test_since_filters_by_timestamp(self):
        def tl(ts, text):
            return json.dumps({"type": "user", "timestamp": ts, "message": {"role": "user", "content": text}})
        with tempfile.TemporaryDirectory() as t:
            j, o = Path(t) / "s.jsonl", Path(t) / "o.md"
            j.write_text("\n".join([tl("2026-01-01T00:00:00Z", "cũ"), tl("2026-01-02T00:00:00Z", "mới")]), encoding="utf-8")
            ec.export(j, o, since="2026-01-02T00:00:00Z")
            md = o.read_text(encoding="utf-8")
            self.assertIn("mới", md)
            self.assertNotIn("cũ", md)

    def test_export_skips_injected_skill_text(self):
        md = self._export([line("user", "Base directory for this skill: /x\n\n" + "long skill body " * 50)])
        self.assertNotIn("long skill body", md)


if __name__ == "__main__":
    unittest.main()
