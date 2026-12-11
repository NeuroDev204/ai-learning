"""Agentic chat capability — bản vá ai-learning (thay agents/chat/capability.py của DeepTutor 1.7.5).

Chat chạy y như bản gốc. Sau đó, nếu câu trả lời là bài giảng về tensor/shape hoặc hàm có tham số,
chạy thêm một bước Visualize (đúng đường VisualizationLoopCapability của DeepTutor) và gắn hình vào
result của lượt chat, để người học thấy hình tương tác ngay dưới bài giảng mà không phải đổi chế độ.
Giao diện cần bản vá chunk 5454 (scripts/deeptutor_patch_web.py) để hiện cả lời giảng lẫn hình.
"""

from __future__ import annotations

import logging
import re

from deeptutor.agents._shared.capability_result import emit_capability_result
from deeptutor.agents.chat.agentic_pipeline import AgenticChatPipeline
from deeptutor.agents.visualize.capability import _VISUALIZE_SAFE_BUILTINS
from deeptutor.core.capability_protocol import TurnCapability
from deeptutor.core.context import UnifiedContext
from deeptutor.runtime.bootstrap.builtin_capabilities import builtin_capability_manifest
from deeptutor.runtime.stream_bus import StreamBus
from deeptutor.visualizers.protocol import (
    REQUESTED_VISUALIZER_KEY,
    VISUALIZATION_RESULT_KEY,
    VISUALIZE_MODE_KEY,
)
from deeptutor.visualizers.registry import get_visualizer_registry

logger = logging.getLogger(__name__)

TENSOR = re.compile(r"tensor|shape|reshape|transpose|stride|broadcast|ma trận|matrix", re.I)
FUNCTION = re.compile(r"sigmoid|learning rate|gradient|đạo hàm|tham số|hàm số|softmax|relu", re.I)
MIN_LESSON_CHARS = 600  # ngắn hơn là câu đáp/chấm câu ôn, không cần hình


def pick_visualizer(answer: str, question: str) -> str | None:
    """tensor_explorer / slider_plot cho bài giảng hợp; None nếu không cần hình."""
    if len(answer) < MIN_LESSON_CHARS:
        return None
    text = answer + " " + question
    tensor, function = len(TENSOR.findall(text)), len(FUNCTION.findall(text))
    if not tensor and not function:
        return None
    return "tensor_explorer" if tensor >= function else "slider_plot"


async def attach_visualization(context: UnifiedContext, stream: StreamBus, answer: str, vid: str):
    """Chạy một bước Visualize trên chính ngữ cảnh lượt chat; trả envelope hoặc None."""
    if get_visualizer_registry().get(vid) is None:
        return None
    saved = (context.user_message, context.allowed_builtin_tools)
    context.metadata[VISUALIZE_MODE_KEY] = True
    context.metadata[REQUESTED_VISUALIZER_KEY] = vid
    context.metadata.pop(VISUALIZATION_RESULT_KEY, None)
    context.user_message = (
        f"Tạo một hình {vid} minh họa đúng ví dụ chính trong bài giảng dưới đây (cùng shape/biểu thức, "
        f"cùng tham số), caption tiếng Việt ngắn.\n\n--- BÀI GIẢNG ---\n{answer[:6000]}"
    )
    allowed = saved[1]
    context.allowed_builtin_tools = (
        list(_VISUALIZE_SAFE_BUILTINS) if allowed is None
        else [n for n in _VISUALIZE_SAFE_BUILTINS if n in set(allowed)]
    )
    try:
        pipeline = AgenticChatPipeline(
            language=context.language, max_rounds=4, temperature=0.15,
            event_source="visualize", event_stage="generating", emit_result=False,
        )
        await pipeline.run(context, stream)
        envelope = context.metadata.get(VISUALIZATION_RESULT_KEY)
        return envelope if isinstance(envelope, dict) else None
    except Exception:  # hình là phần thêm: lỗi ở đây không được làm hỏng bài giảng
        logger.warning("chat visualization failed", exc_info=True)
        return None
    finally:
        context.user_message, context.allowed_builtin_tools = saved
        context.metadata.pop(VISUALIZE_MODE_KEY, None)
        context.metadata.pop(REQUESTED_VISUALIZER_KEY, None)


class ChatCapability(TurnCapability):
    manifest = builtin_capability_manifest("chat")

    async def run(self, context: UnifiedContext, stream: StreamBus) -> None:
        pipeline = AgenticChatPipeline(language=context.language, emit_result=False)
        payload = dict(await pipeline.run(context, stream) or {})
        vid = pick_visualizer(str(payload.get("response") or ""), context.user_message or "")
        if vid:
            envelope = await attach_visualization(context, stream, str(payload["response"]), vid)
            if envelope:
                # Giao diện vẽ hình từ result có render_type/renderer; response vẫn là lời giảng.
                payload = {**envelope, **payload}
        await emit_capability_result(
            stream, payload, source=getattr(pipeline, "event_source", "chat"), usage=pipeline.usage
        )
