import asyncio, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "deeptutor" / "patches"))
import chat_visuals as cv

PARA = "Đoạn văn giải thích khái niệm bằng lời, khá dài. " * 12  # > 500 ký tự


class SplitTest(unittest.TestCase):
    def test_split_by_headings(self):
        parts = cv.split_concepts("intro\n## A\n" + "x" * 500 + "\n## B\n" + "y" * 500)
        self.assertEqual(len(parts), 2)
        self.assertTrue(parts[0].startswith("intro"))
        self.assertIn("## A", parts[0])
        self.assertTrue(parts[1].startswith("## B"))

    def test_split_no_heading(self):
        self.assertEqual(cv.split_concepts("không có tiêu đề"), ["không có tiêu đề"])

    def test_split_ignores_headings_in_fence(self):
        code = "```python\n## note một\nx = 1\n## note hai\n```\n"
        ans = "## Thật\n" + PARA + "\n" + code + "## Hai\n" + PARA
        parts = cv.split_concepts(ans)
        self.assertEqual(len(parts), 2)
        self.assertIn("## note hai", parts[0])
        self.assertEqual(len(cv.split_concepts("## A\n~~~\n## x\n~~~\n")), 1)
        self.assertEqual(len(cv.split_concepts("## A\r\n  ```\r\n## x\r\n```\r\n## B\r\ny")), 2)

    def test_split_unclosed_fence(self):
        parts = cv.split_concepts("## A\n" + PARA + "\n```python\n## trong code\nx = 1\n")
        self.assertEqual(len(parts), 1)


class ShouldDrawTest(unittest.TestCase):
    def test_should_draw_skips(self):
        self.assertFalse(cv.should_draw("## Từ vựng\n" + PARA))
        # luật mới: code là thuật toán nên được vẽ (trước đây mục toàn code bị bỏ)
        self.assertTrue(cv.should_draw("## Code\n```python\n" + "x = 1\n" * 100 + "```\n"))
        self.assertFalse(cv.should_draw("## Ý\n" + "\n".join(f"- ý ngắn số {i}" for i in range(60))))
        self.assertTrue(cv.should_draw("## Softmax\n" + PARA))
        self.assertFalse(cv.should_draw("## Chỉ có tiêu đề"))

    def test_skip_heading_anchored_at_start(self):
        for h in ("## Mục tiêu bài học", "### 1. Tóm tắt", "## 🎯 Mục tiêu", "## Bước tiếp theo", "## 2) Từ vựng"):
            self.assertFalse(cv.should_draw(h + "\n" + PARA), h)
        for h in ("## Hàm mục tiêu", "## Tối ưu hóa mục tiêu", "## Hàm số và thuật ngữ", "## 3. Gradient descent"):
            self.assertTrue(cv.should_draw(h + "\n" + PARA), h)


class PickTest(unittest.TestCase):
    def test_pick(self):
        self.assertEqual(cv.pick_visualizer("reshape đổi shape của tensor, shape mới"), "tensor_explorer")
        self.assertEqual(cv.pick_visualizer("sigmoid với a*x+b"), "slider_plot")
        self.assertEqual(cv.pick_visualizer("tính W*x rồi x*x, không có hàm nào để kéo"), "flow_replay")
        self.assertEqual(
            cv.pick_visualizer("softmax: trừ max rồi exp, đạo hàm, gradient"), "flow_replay"
        )


class PlanTest(unittest.TestCase):
    def sec(self, n):
        return f"## Khái niệm {n}\n" + PARA

    def test_plan_no_heading_one_figure(self):
        answer = (PARA * 2)[:700]
        self.assertGreaterEqual(len(answer), 600)
        self.assertEqual(cv.plan_visuals(answer), [(answer, "flow_replay")])

    def test_plan_limits(self):
        self.assertEqual(cv.plan_visuals("ngắn" * 10), [])
        six = "\n".join(self.sec(i) for i in range(6))
        self.assertEqual(len(cv.plan_visuals(six)), 1)  # mỗi câu trả lời đúng một hình trọng tâm
        skip = "## Tóm tắt\n" + PARA + "\n" + self.sec(1) + "\n" + self.sec(2)
        self.assertEqual(len(cv.plan_visuals(skip)), 1)
        self.assertEqual(cv.plan_visuals("## Tóm tắt\n" + PARA), [])

    def test_focus_figure_carries_whole_answer(self):
        # Hình trọng tâm nhận cả bài (ví dụ số có thể ở mục khác) và tên mục cần vẽ.
        ans = self.sec(0) + "\n## Ví dụ chạy\nVí dụ x = [1000, 1001].\n```python\nc = max(x)\n```\n"
        (sec, vid), = cv.plan_visuals(ans)
        self.assertTrue(sec.startswith("MỤC TRỌNG TÂM cần vẽ: Ví dụ chạy"))
        self.assertIn(self.sec(0).strip(), sec)


class AttachAllTest(unittest.TestCase):
    def run_all(self, plan, attach, timeout=0.05):
        return asyncio.run(cv.attach_all(plan, attach, timeout))

    def test_timeout_stops_loop_keeps_done_figures_and_cancels_inner(self):
        calls, cleaned = [], []

        async def attach(section, vid):
            calls.append(vid)
            try:
                if section == "slow":
                    await asyncio.sleep(5)
                return {"vid": vid}
            finally:
                cleaned.append(vid)  # finally của attach_visualization phải chạy khi bị huỷ

        envs = self.run_all([("a", "flow_replay"), ("slow", "slider_plot"), ("c", "flow_replay")], attach)
        self.assertEqual(envs, [{"vid": "flow_replay"}])
        self.assertEqual(calls, ["flow_replay", "slider_plot"])  # mục thứ ba bị bỏ qua
        self.assertEqual(cleaned, ["flow_replay", "slider_plot"])

    def test_none_skipped_and_order_kept(self):
        async def attach(section, vid):
            return None if section == "x" else {"s": section}

        self.assertEqual(self.run_all([("a", "v"), ("x", "v"), ("b", "v")], attach), [{"s": "a"}, {"s": "b"}])

    def test_capability_prompt_and_wiring(self):
        # chat_capability import module của DeepTutor nên chỉ kiểm bằng văn bản
        src = (Path(cv.__file__).parent / "chat_capability.py").read_text(encoding="utf-8")
        for need in ("Không dùng số hay ví dụ của ví dụ mẫu trong hướng dẫn; chỉ dùng số trong đoạn bài giảng.",
                     "Gọi submit_visualization đúng một lần với đủ các tham số: visualizer, payload, title, description, alt_text.",
                     "await attach_all("):
            self.assertIn(need, src)

    def test_figure_timeout_is_60s(self):
        self.assertEqual(cv.FIGURE_TIMEOUT_S, 60)


class RichSectionTest(unittest.TestCase):
    """Mục có thuật toán/code hoặc công thức toán luôn được vẽ, kể cả ngắn hoặc toàn code."""

    CODE = "## Chạy thử\nGõ đoạn này:\n```python\nc = max(x)\ny = exp(x - c)\n```\n"
    MATH = "## Công thức\nSoftmax cho lớp $i$ là $$p_i = \\frac{e^{x_i}}{\\sum_j e^{x_j}}$$ trên mọi logit.\n"

    def test_short_code_section_is_drawn(self):
        self.assertEqual([v for _, v in cv.plan_visuals(self.CODE)], ["flow_replay"])

    def test_short_math_section_is_drawn(self):
        self.assertEqual(len(cv.plan_visuals(self.MATH)), 1)

    def test_code_heavy_section_is_drawn(self):
        big = "## Cài đặt\n```python\n" + "x = f(x)\n" * 80 + "```\n"
        self.assertEqual(len(cv.plan_visuals(big)), 1)

    def test_numbered_algorithm_steps_are_drawn(self):
        steps = "## Thuật toán\nThuật toán chạy như sau:\n1. Lấy max\n2. Trừ max\n3. Lấy exp\n"
        self.assertEqual(len(cv.plan_visuals(steps)), 1)

    def test_skip_heading_still_wins_over_code(self):
        self.assertEqual(cv.plan_visuals("## Ôn tập\n```python\nx = 1\n```\n" + PARA), [])

    def test_plain_short_answer_still_skipped(self):
        self.assertEqual(cv.plan_visuals("## Chào\nĐúng rồi, bạn hiểu đúng."), [])

    def test_focus_prefers_code_over_plain(self):
        plain = [f"## Khái niệm {i}\n{PARA}" for i in range(3)]
        answer = "\n".join([plain[0], self.CODE, plain[1], self.MATH, plain[2]])
        (sec, _), = cv.plan_visuals(answer)
        self.assertTrue(sec.startswith("MỤC TRỌNG TÂM cần vẽ: Chạy thử"))


class ArrayRoutingTest(unittest.TestCase):
    def test_array_section_wins_focus(self):
        a = "## Công thức\nSoftmax là $p_i = e^{x_i}$ cho mọi logit trong vector đầu vào.\n"
        b = "## Bubble sort\nThuật toán sắp xếp nổi bọt so sánh hai ô kề nhau rồi đổi chỗ.\n```python\nfor i in range(n): pass\n```\n"
        self.assertEqual([v for _, v in cv.plan_visuals(a + b)], ["array_replay"])

    def test_non_array_section_unchanged(self):
        self.assertEqual(cv.pick_visualizer("## Softmax\nTrừ max rồi lấy exp, chia tổng."), "flow_replay")
        self.assertEqual(cv.pick_visualizer("reshape đổi shape, transpose đổi stride"), "tensor_explorer")


if __name__ == "__main__":
    unittest.main()
