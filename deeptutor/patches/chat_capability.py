"""Agentic chat capability — bản vá ai-learning (thay agents/chat/capability.py của DeepTutor 1.7.5).

Chat chạy y như bản gốc. Sau đó, nếu câu trả lời là bài giảng dài, chạy thêm
một bước Visualize cho mỗi mục khái niệm (tối đa MAX_VISUALS, xem chat_visuals.py;
đúng đường VisualizationLoopCapability của DeepTutor) và gắn các hình vào result của lượt chat, để người học thấy hình tương tác ngay dưới bài giảng mà không phải đổi chế độ.
Giao diện cần bản vá chunk 5454 (scripts/deeptutor_patch_web.py) để hiện cả lời giảng lẫn hình.
"""

from __future__ import annotations

import logging

from deeptutor.agents._shared.capability_result import emit_capability_result
from deeptutor.agents.chat.agentic_pipeline import AgenticChatPipeline
from deeptutor.agents.chat.chat_visuals import attach_all, plan_visuals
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


async def attach_visualization(context: UnifiedContext, stream: StreamBus, section: str, vid: str):
    """Chạy một bước Visualize cho một mục khái niệm trên chính ngữ cảnh lượt chat; trả envelope hoặc None."""
    if get_visualizer_registry().get(vid) is None:
        return None
    saved = (context.user_message, context.allowed_builtin_tools)
    context.metadata[VISUALIZE_MODE_KEY] = True
    context.metadata[REQUESTED_VISUALIZER_KEY] = vid
    context.metadata.pop(VISUALIZATION_RESULT_KEY, None)
    context.user_message = (
        f"Tạo một hình {vid} minh họa đúng khái niệm trong đoạn bài giảng dưới đây; "
        "mọi số lấy từ đoạn này; mọi chữ trong hình (title, label, note, caption) bằng tiếng Việt. "
        "Không dùng số hay ví dụ của ví dụ mẫu trong hướng dẫn; chỉ dùng số trong đoạn bài giảng. "
        f"Gọi submit_visualization đúng một lần với đủ các tham số: visualizer, payload, title, description, alt_text.\n\n--- ĐOẠN ---\n{section[:6000]}"
    )
    if vid == "flow_replay" and "```" in section:
        # Đoạn có code/thuật toán: hình là lần chạy từng dòng trên ví dụ số của đoạn.
        context.user_message = (
            "Đoạn này có thuật toán hoặc code: vẽ lần chạy thuật toán từng bước với số cụ thể của ví dụ trong đoạn "
            "(mỗi bước một phép tính, hiện giá trị biến sau phép tính). " + context.user_message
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
        # Mỗi lượt Visualize ghi đè model_turn/provider_response_state của lượt chat; lưu rồi trả lại để
        # chat_history.db giữ đúng lịch sử mô hình của lượt chat (executor đọc hai giá trị này sau run()).
        turn = context.runtime.model_turn
        response_state = context.runtime.provider_response_state
        envs = []
        try:
            envs = await attach_all(
                plan_visuals(str(payload.get("response") or "")),
                lambda section, vid: attach_visualization(context, stream, section, vid),
            )
        finally:
            context.runtime.model_turn = turn
            context.runtime.provider_response_state = response_state
            context.metadata.pop(VISUALIZATION_RESULT_KEY, None)
        if envs:
            # Giao diện vẽ hình từ result có render_type/renderer; response vẫn là lời giảng.
            payload = {**envs[0], **payload, "visualizations": envs}
        await emit_capability_result(
            stream, payload, source=getattr(pipeline, "event_source", "chat"), usage=pipeline.usage
        )
