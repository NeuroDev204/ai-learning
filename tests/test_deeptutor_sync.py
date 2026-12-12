import json, shutil, sqlite3, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import deeptutor_sync as s
import progress


def make_db(p: Path):
    c = sqlite3.connect(p)
    c.execute("create table sessions (id text, title text, deleted_at real)")
    c.execute("create table messages (id integer primary key, session_id text, role text, content text)")
    c.execute("create table turns (id text primary key, session_id text, capability text, status text,"
              " created_at real, assistant_message_id integer)")
    c.execute("create table turn_events (id integer primary key autoincrement, turn_id text, seq integer, type text,"
              " source text, stage text, content text, metadata_json text, timestamp real, created_at real)")
    c.commit()
    return c


class SyncTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        for lid in ("00-a/01-x", "00-a/02-y"):
            (self.root / "upstream" / "phases" / lid).mkdir(parents=True)
        (self.root / "upstream" / "phases" / "00-a/02-y" / "docs").mkdir()
        (self.root / "upstream" / "phases" / "00-a/02-y" / "docs" / "en.md").write_text("bài y")
        progress.regen(self.root / "upstream", self.root / "PROGRESS.md")
        self.data = self.root / "deeptutor" / "data"
        (self.data / "user").mkdir(parents=True)
        self.db = make_db(self.data / "user" / "chat_history.db")
        self.published = []

    def tearDown(self):
        self.db.close()
        self.tmp.cleanup()

    def add(self, sid, role, content):
        self.db.execute("insert or ignore into sessions values (?, 't', null)", (sid,))
        self.db.execute("insert into messages (session_id, role, content) values (?,?,?)", (sid, role, content))
        self.db.commit()

    def fake(self, prompt, key, model):
        return {"bai_giang": "# Bài giảng\nG", "ghi_chu": "# Ghi chú\n## Trạng thái hiện tại\nXong phần X.\n", "on_tap": "# Ôn\nB"}

    def tick(self):
        return s.tick(self.root, self.data, call=self.fake, do_publish=lambda r, j: self.published.append(j))

    def test_trigger_regex(self):
        for ok in ("xong bài", " Xong Bài! ", "xong bài."):
            self.assertTrue(s.TRIGGER.match(ok), ok)
        for no in ("xong bài 2 chưa?", "chưa xong bài", "xong"):
            self.assertFalse(s.TRIGGER.match(no), no)

    def test_rules_ask_for_visuals(self):
        # chat thường chỉ hiển thị khối ```mermaid; thanh trượt/chart cần người học bật chế độ Visualize
        for name in ("## <tên khái niệm>", "flow_replay", "tensor_explorer", "slider_plot", "trả lời trước",
                     "submit_visualization", "không bảo người học chuyển chế độ Visualize",
                     "ví dụ đời thường nằm trong chính mục đó, không tách thành mục riêng"):
            self.assertIn(name, s.RULES)
        for name in ("classDef", "MỖI câu trả lời"):
            self.assertNotIn(name, s.RULES)
        self.assertNotIn("geogebra", s.RULES)  # chưa cài trong DeepTutor này
        self.assertLessEqual(len(s.RULES.splitlines()), 10)  # RULES vào mọi chat: không để phình

    def test_first_tick_ignores_old_messages_and_sets_journal(self):
        self.add("a", "user", "xong bài")
        self.assertEqual(self.tick(), "journal updated")
        j = json.loads((self.data / "learning_journal" / "journal.json").read_text())
        self.assertTrue(j["mission"]["topic"].endswith("00-a/01-x"))
        self.assertEqual(j["mission"]["why"], s.RULES)
        self.assertEqual(self.tick(), "idle")
        self.assertEqual(self.published, [])

    def test_xong_bai_makes_notes_advances_and_publishes(self):
        self.tick()
        self.add("a", "user", "dạy mình bài 1")
        self.add("a", "assistant", "đây là bài 1")
        self.add("a", "user", "xong bài")
        self.add("a", "assistant", "ok")
        self.assertEqual(self.tick(), "done 00-a/01-x -> 00-a/02-y")
        d = self.root / "lessons" / "00-a/01-x"
        chat = (d / "nhat-ky-chat.md").read_text()
        self.assertIn("dạy mình bài 1", chat)
        self.assertNotIn("xong bài", chat)
        self.assertIn("[x] 00-a/01-x", (self.root / "PROGRESS.md").read_text())
        self.assertTrue((self.root / "lessons" / "00-a/02-y").is_dir())
        self.assertEqual(self.published[0]["paths"], ["lessons/00-a/01-x", "lessons/00-a/02-y", "PROGRESS.md"])
        j = json.loads((self.data / "learning_journal" / "journal.json").read_text())
        self.assertTrue(j["mission"]["topic"].endswith("00-a/02-y"))
        self.assertIn("Xong phần X", j["last_session"]["summary"])
        self.assertEqual(self.tick(), "idle")  # không xử lý lại

    @unittest.skipUnless(shutil.which("node"), "cần node")
    def test_xong_bai_embeds_flow_figures(self):
        self.tick()
        self.add("a", "user", "dạy mình bài 1")
        self.add("a", "assistant", "đây là bài 1")
        ex = (Path(__file__).resolve().parent.parent / "deeptutor/visualizers/flow_replay/example.json").read_text()
        env = {"visualizations": [{"render_type": "flow_replay", "payload": {"data": json.loads(ex)}}]}
        self.db.execute("insert into turns values ('t','a','chat','completed',1,2)")
        self.db.execute("insert into turn_events (turn_id,seq,type,metadata_json,timestamp,created_at)"
                        " values ('t',0,'result',?,0,0)", (json.dumps(env),))
        self.add("a", "user", "xong bài")
        prompts = []
        def fake(prompt, key, model):
            prompts.append(prompt)
            return self.fake(prompt, key, model)
        s.tick(self.root, self.data, call=fake, do_publish=lambda r, j: None)
        self.assertIn("hinh/flow-1.svg", prompts[0])
        self.assertTrue((self.root / "lessons" / "00-a/01-x" / "hinh" / "flow-1.svg").read_text().startswith("<svg"))

    def test_imported_sessions_ignored(self):
        self.tick()
        self.add("imported_claude_code_x", "user", "xong bài")
        self.assertEqual(self.tick(), "idle")

    def test_publish_failure_retried_without_redoing_notes(self):
        self.tick()
        self.add("a", "user", "xong bài")
        def boom(r, j):
            raise RuntimeError("push lỗi")
        with self.assertRaises(RuntimeError):
            s.tick(self.root, self.data, call=self.fake, do_publish=boom)
        self.assertEqual(self.tick(), "idle")  # chỉ thử publish lại
        self.assertEqual(len(self.published), 1)
        self.assertNotIn("[x] 00-a/02-y", (self.root / "PROGRESS.md").read_text())

    def test_kb_files(self):
        f = s.kb_files(self.root, "00-a/02-y", "00-a/01-x")
        self.assertEqual(sorted(f), ["goc__02-y_docs_en.md", "hoc__01-x__ghi-chu.md", "hoc__01-x__on-tap.md"])

    def test_commit_push_refuses_secrets(self):
        import subprocess
        r = self.root
        subprocess.run(["git", "init", "-q"], cwd=r, check=True)
        (r / "leak.md").write_text("key AIzaSyA1234567890abcdefghijklmnopqrstuv\n")
        with self.assertRaises(RuntimeError):
            s.commit_push(r, ["leak.md"], "x")
        self.assertEqual(subprocess.run(["git", "diff", "--cached", "--name-only"], cwd=r,
                                        capture_output=True, text=True).stdout, "")


if __name__ == "__main__":
    unittest.main()
