import json, shutil, sqlite3, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import flow_figures as ff

EXAMPLE = json.loads((Path(__file__).resolve().parent.parent / "deeptutor/visualizers/flow_replay/example.json").read_text())

FAKE_KEY = "sk-" + "abcdefghij" * 3  # ghép để không là khóa nguyên văn trong repo


def env(rt, data):
    return {"schema_version": 1, "render_type": rt, "renderer": rt, "payload": {"format": "json", "data": data}}


def make_db(p: Path):
    c = sqlite3.connect(p)
    c.execute("create table turns (id text primary key, session_id text, capability text, status text, created_at real,"
              " assistant_message_id integer)")
    c.execute("create table turn_events (id integer primary key autoincrement, turn_id text, seq integer, type text,"
              " source text, stage text, content text, metadata_json text, timestamp real, created_at real)")
    return c


class FigureTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def add(self, c, tid, sid, created, mid, events):
        c.execute("insert into turns values (?,?,?,?,?,?)", (tid, sid, "chat", "completed", created, mid))
        for seq, (typ, meta) in enumerate(events):
            c.execute("insert into turn_events (turn_id, seq, type, metadata_json, timestamp, created_at) values (?,?,?,?,0,0)",
                      (tid, seq, typ, meta if isinstance(meta, str) else json.dumps(meta)))

    def test_collect_reads_visualizations(self):
        db = self.dir / "c.db"
        c = make_db(db)
        a, b = {**EXAMPLE, "title": "A"}, {**EXAMPLE, "title": "B"}
        self.add(c, "t2", "s", 2, 6, [("result", {"render_type": "flow_replay", "payload": {"data": json.dumps(b)}})])  # phẳng + chuỗi JSON
        self.add(c, "t1", "s", 1, 4, [("progress", {}), ("result", {"visualizations": [
            env("tensor_explorer", {"x": 1}), env("flow_replay", a), env("flow_replay", {**EXAMPLE, "title": "A2"})]})])
        self.add(c, "t6", "s", 2.2, 5, [("result", {**env("flow_replay", {**EXAMPLE, "title": "D"}),
                                                 "visualizations": [env("flow_replay", {**EXAMPLE, "title": "D"})]})])  # phẳng + visualizations: không nhân đôi
        self.add(c, "t3", "s", 3, 10, [("result", {"visualizations": [env("flow_replay", {"title": "LATE"})]})])  # sau mốc
        self.add(c, "t4", "other", 1, 2, [("result", {"visualizations": [env("flow_replay", {"title": "OTHER"})]})])
        self.add(c, "t5", "s", 2.5, 5, [("result", "{hỏng"), ("result", {"visualizations": "x"}), ("result", {"payload": 3})])
        c.commit(); c.close()
        got = ff.collect(db, "s", 9)
        self.assertEqual([p["title"] for p in got], ["A", "A2", "B", "D"])

    def test_collect_without_tables(self):
        db = self.dir / "c.db"
        sqlite3.connect(db).execute("create table messages (id integer)").connection.commit()
        self.assertEqual(ff.collect(db, "s", 9), [])

    def test_export_skips_without_node(self):
        self.assertEqual(ff.export([EXAMPLE], self.dir / "hinh", node="khong-co-node"), [])

    @unittest.skipUnless(shutil.which("node"), "cần node")
    def test_export_writes_svg(self):
        p = {**EXAMPLE, "title": "Khóa " + FAKE_KEY}
        out = ff.export([p, {"nodes": []}], self.dir / "hinh")
        self.assertEqual([o["file"] for o in out], ["hinh/flow-1.svg"])
        self.assertIn("<svg", (self.dir / "hinh" / "flow-1.svg").read_text())
        self.assertEqual(out[0]["caption"], EXAMPLE["caption"])
        self.assertNotIn(FAKE_KEY, json.dumps(out) + (self.dir / "hinh" / "flow-1.svg").read_text())



ARRAY_EX = json.loads((Path(__file__).resolve().parent.parent / "deeptutor/visualizers/array_replay/example.json").read_text())


class ArrayFigureTests(unittest.TestCase):
    """Hình thuật toán trên mảng (array_replay) cũng vào ghi chú, dưới dạng dải các khung quan trọng."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_collect_keeps_array_replay_in_order(self):
        db = self.dir / "c.db"
        c = make_db(db)
        FigureTests.add(None, c, "t1", "s", 1, 4, [("result", {"visualizations": [env("array_replay", ARRAY_EX)]})])
        FigureTests.add(None, c, "t2", "s", 2, 6, [("result", {"visualizations": [env("flow_replay", EXAMPLE)]})])
        c.commit(); c.close()
        got = ff.collect(db, "s", 9)
        self.assertEqual([p["title"] for p in got], [ARRAY_EX["title"], EXAMPLE["title"]])

    @unittest.skipUnless(shutil.which("node"), "cần node")
    def test_export_array_and_flow_both_become_svg(self):
        db = self.dir / "c.db"
        c = make_db(db)
        FigureTests.add(None, c, "t1", "s", 1, 4, [("result", {"visualizations": [env("array_replay", {**ARRAY_EX, "caption": FAKE_KEY})]})])
        FigureTests.add(None, c, "t2", "s", 2, 6, [("result", {"visualizations": [env("flow_replay", EXAMPLE)]})])
        c.commit(); c.close()
        out = ff.export(ff.collect(db, "s", 9), self.dir / "hinh")
        self.assertEqual([o["file"] for o in out], ["hinh/flow-1.svg", "hinh/flow-2.svg"])
        arr = (self.dir / "hinh" / "flow-1.svg").read_text()
        self.assertIn("Ban đầu", arr)  # dải khung của array_replay, không phải sơ đồ luồng
        self.assertNotIn(FAKE_KEY, arr + json.dumps(out))
        self.assertIn("<svg", (self.dir / "hinh" / "flow-2.svg").read_text())


if __name__ == "__main__":
    unittest.main()
