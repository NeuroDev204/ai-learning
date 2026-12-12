"""Chọn mục nào của bài giảng được vẽ hình và vẽ bằng visualizer nào (ai-learning).

Python thuần, không import DeepTutor, để test được từ tests/. Được mount cạnh capability.py trong container.
"""

from __future__ import annotations

import asyncio
import logging
import re

logger = logging.getLogger(__name__)

MIN_LESSON_CHARS = 600  # cả câu trả lời ngắn hơn là câu đáp/chấm câu ôn, không cần hình
MIN_SECTION_CHARS = 400
FIGURE_TIMEOUT_S = 60  # quá hạn thì bỏ hình đó và các hình còn lại; DeepTutor có thể thử lại 429 tới ~500 s
MAX_VISUALS = 1  # người học muốn mỗi câu trả lời đúng một hình trọng tâm
FOCUS_CONTEXT_CHARS = 6000  # bài ngắn hơn thì gửi cả bài làm ngữ cảnh cho hình trọng tâm

HEADING = re.compile(r"^#{2,3}\s", re.M)
# Chỉ bỏ qua khi chữ đầu tiên của tiêu đề là một từ khoá (sau `##`, số thứ tự, emoji): "Hàm mục tiêu" vẫn được vẽ.
SKIP_HEADING = r"^#{2,3}[\W\d_]*(?:tóm tắt|từ vựng|thuật ngữ|bài tập|câu hỏi|ôn tập|mục tiêu|bước tiếp)"
TENSOR = r"shape|reshape|transpose|stride|broadcast"
SLIDER = r"sigmoid|tanh|learning rate|tốc độ học|thanh trượt"
# Thuật toán chạy trên mảng: vẽ cột + con trỏ i, j chuyển động (array_replay).
ARRAY = (r"sắp xếp|\bsort|bubble|nổi bọt|tìm kiếm nhị phân|binary search|hai con trỏ|two[- ]pointers?"
         r"|hoán đổi|đổi chỗ|\bswap|đảo ngược mảng|duyệt mảng")
LIST_LINE = re.compile(r"^(?:[-*]|\d+\.)\s")
MIN_RICH_CHARS = 60  # mục có thuật toán/công thức ngắn đến đâu cũng vẽ (trừ lời đáp một dòng)
MATH = re.compile(r"\$\$|(?<!\\)\$[^$\n]+\$|\\\[|\\\(")
ALGO = re.compile(r"thuật toán|algorithm|vòng lặp|từng bước", re.I)


def _heading_lines(lines: list[str]) -> list[int]:
    """Chỉ số các dòng tiêu đề nằm ngoài khối code (``` hoặc ~~~, fence không đóng thì tới hết bài)."""
    out, fenced = [], False
    for i, line in enumerate(lines):
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
        elif not fenced and HEADING.match(line):
            out.append(i)
    return out


def split_concepts(answer: str) -> list[str]:
    lines = answer.splitlines(keepends=True)
    starts = _heading_lines(lines)
    if not starts:
        return [answer]
    starts[0] = 0  # phần mở đầu gộp vào mục đầu
    return ["".join(lines[a:b]) for a, b in zip(starts, starts[1:] + [len(lines)])]


def is_rich(section: str) -> bool:
    """Có code, công thức toán hoặc nói tới thuật toán: luôn đáng một hình chạy từng bước."""
    lines = section.splitlines()
    return any(l.lstrip().startswith(("```", "~~~")) for l in lines) or bool(MATH.search(section) or ALGO.search(section) or re.search(ARRAY, section, re.I))


def _score(section: str) -> int:
    if re.search(ARRAY, section, re.I):
        return 3
    if any(l.lstrip().startswith(("```", "~~~")) for l in section.splitlines()):
        return 2
    return 1 if is_rich(section) else 0


def should_draw(section: str) -> bool:
    lines = section.splitlines()
    heading = next((lines[i] for i in _heading_lines(lines)), "")
    if re.search(SKIP_HEADING, heading, re.I):
        return False
    if is_rich(section):
        return len(section) >= MIN_RICH_CHARS
    if len(section) < MIN_SECTION_CHARS:
        return False
    in_code = 0
    fenced = False
    for line in lines:
        if line.lstrip().startswith("```"):
            fenced = not fenced
            in_code += len(line) + 1
        elif fenced:
            in_code += len(line) + 1
    if in_code > 0.6 * len(section):
        return False
    body = [l.strip() for l in lines if l.strip() and not HEADING.match(l)]
    return not all(LIST_LINE.match(l) and len(l) <= 80 for l in body)


def pick_visualizer(section: str) -> str:
    if re.search(ARRAY, section, re.I):
        return "array_replay"
    if len(re.findall(TENSOR, section, re.I)) >= 2:
        return "tensor_explorer"
    if re.search(SLIDER, section, re.I):
        return "slider_plot"
    return "flow_replay"


def plan_visuals(answer: str) -> list[tuple[str, str]]:
    sections = [s for s in split_concepts(answer) if should_draw(s)]
    if len(answer) < MIN_LESSON_CHARS:
        sections = [s for s in sections if is_rich(s)]  # câu đáp ngắn chỉ vẽ khi có thuật toán/công thức
    if len(sections) > MAX_VISUALS:  # giữ mục đáng vẽ nhất (mảng > code > công thức/thuật toán > lời), rồi trả về thứ tự bài
        keep = sorted(range(len(sections)), key=lambda i: (-_score(sections[i]), i))[:MAX_VISUALS]
        sections = [sections[i] for i in sorted(keep)]
    picked = sections
    out, seen = [], set()
    for s in picked:
        vid = pick_visualizer(s)
        if vid in ("slider_plot", "tensor_explorer") and vid in seen:
            vid = "flow_replay"  # mỗi câu trả lời chỉ một thanh trượt và một tensor_explorer; còn lại vẽ luồng
        seen.add(vid)
        out.append((s, vid))
    if MAX_VISUALS == 1 and out and out[0][0] != answer and len(answer) <= FOCUS_CONTEXT_CHARS:
        # Một hình cho cả câu trả lời: gửi cả bài (ví dụ số có thể nằm ở mục khác), chỉ rõ mục trọng tâm.
        head = out[0][0].strip().splitlines()[0].lstrip("# ").strip()
        out = [(f"MỤC TRỌNG TÂM cần vẽ: {head}\n\n{answer}", out[0][1])]
    return out


async def attach_all(plan, attach, timeout: float = FIGURE_TIMEOUT_S) -> list:
    """Gọi attach(section, vid) lần lượt; mỗi lời gọi có hạn `timeout` giây. Quá hạn: ghi cảnh báo và dừng,
    các hình đã làm xong vẫn được giữ (lời giảng không bị ảnh hưởng)."""
    envs = []
    for section, vid in plan:
        try:
            env = await asyncio.wait_for(attach(section, vid), timeout)
        except asyncio.TimeoutError:
            logger.warning("chat visualization %s quá %ss, bỏ các hình còn lại", vid, timeout)
            break
        if env:
            envs.append(env)
    return envs
