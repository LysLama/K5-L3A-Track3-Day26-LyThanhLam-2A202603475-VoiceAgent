# Kiến trúc hệ thống — Trợ lý Giọng nói Ký túc xá Sinh viên

- **Sinh viên thực hiện**: Lý Thanh Lâm — MSSV `2A202603475` — Lớp `L3A`
- **Repository**: `K5-L3A-Track3-Day26-LyThanhLam-2A202603475-VoiceAgent`

## 1. Tổng quan hệ thống

Hệ thống là một **Voice Agent hỏi đáp tiếng Việt thời gian thực** xây dựng trên kiến trúc cascade của **Pipecat** (`pipecat-ai 1.18.0`), phục vụ domain **Ký túc xá Sinh viên (Campus Dormitory FAQ)**.

- **Trong phạm vi (In-domain)**: 18 chủ đề thực tế trong `knowledge/faq.md` gồm giờ đóng/mở cửa, đăng ký khách thăm, phí lưu trú, tính tiền điện nước, báo hỏng thiết bị, làm lại thẻ từ, giặt sấy tự động, gửi xe, wifi, nấu ăn, đổi phòng, giờ yên tĩnh, y tế khẩn cấp ban đêm, nhận hàng shipper, phòng tự học, phòng gym, đồ thất lạc và thủ tục trả phòng.
- **Ngoài phạm vi (Out-of-scope)**: Mọi câu hỏi không có trong tài liệu (giá vàng, thời tiết, học phí chuyên ngành, công thức nấu ăn, thể thao...) đều được từ chối lịch sự, tuyệt đối không bịa thông tin.

```mermaid
flowchart TD
    U["Người dùng (Chrome/Edge Mic)"] --> T_IN["Pipecat SmallWebRTC Input"]
    T_IN --> VAD["Silero VAD (stop_secs=0.25, conf=0.7)"]
    VAD --> STT["Groq Whisper STT (whisper-large-v3-turbo, vi)"]
    STT --> UAGG["LLMUserAggregator"]
    UAGG --> LLM["Groq LLM (openai/gpt-oss-20b, temp=0.2)"]
    LLM <--> TOOL["Tool: search_knowledge(query) -> knowledge/faq.md"]
    LLM --> TTS["Cartesia Sonic-3 Streaming TTS (vi, GenerationConfig)"]
    TTS --> T_OUT["Pipecat SmallWebRTC Output (Speaker)"]
    T_OUT --> AAGG["LLMAssistantAggregator"]
    UAGG -.-> OBS["TurnLatencyObserver (Bonus C)"]
    T_OUT -.-> OBS
    OBS -.-> LOG[("logs/transcript-*.jsonl")]
```

## 2. Thành phần và cấu hình chốt

| Thành phần | Nhà cung cấp / Công nghệ | Cấu hình chốt (`.env`) | Ghi chú |
| --- | --- | --- | --- |
| Transport | Pipecat SmallWebRTC | `http://localhost:7860/client` | Độ trễ thấp, hỗ trợ ngắt lời (barge-in) |
| VAD & Turn-taking | Silero VAD | `VAD_STOP_SECS=0.25`, `VAD_CONFIDENCE=0.7`, `ALLOW_INTERRUPTIONS=true` | Cân bằng giữa tốc độ ngắt lượt và tránh cắt ngang câu tiếng Việt |
| Speech-to-Text | Groq Whisper (`STT_PROVIDER=groq`) | `STT_MODEL=whisper-large-v3-turbo`, `AGENT_LANGUAGE=vi`, `STT_PROMPT=<từ vựng KTX>`, `temperature=0.0` | Nhanh hơn `whisper-large-v3` ~19%; `STT_PROMPT` sửa triệt để 3/3 lỗi đồng âm (*giặt sấy, bưu phẩm, bàn giao*) |
| LLM | Groq OpenAI-compatible (`LLM_PROVIDER=openai`) | `LLM_MODEL=openai/gpt-oss-20b`, `LLM_TEMPERATURE=0.2`, `LLM_MAX_TOKENS=512` | Gọi tool `search_knowledge` ổn định 100% (20/20 lượt) |
| Text-to-Speech | Cartesia Sonic-3 (`TTS_PROVIDER=cartesia`, fallback `gtts`/`edge`/`openai`) | `TTS_MODEL=sonic-3`, `TTS_VOICE=b8cd71e3-bc14-4538-a530-d6314731c036`, `TTS_SPEED=1.0`, `TTS_EMOTION=content` | Streaming TTFA trung bình **408.5 ms** (min **189.1 ms**), giọng tiếng Việt tự nhiên, không rè |
| Knowledge Base | `KnowledgeBase` (unigram + bigram TF-IDF) | `KNOWLEDGE_PATH=knowledge/faq.md` (18 mục), `KB_TOP_K=3`, `KB_MIN_SCORE=0.2` | Đạt 100% (20/20) trên `voice-agent eval` |
| Latency Observer | `TurnLatencyObserver` + CLI `voice-agent latency` | Ghi tự động `role="metric", latency_ms` vào JSONL | Hoàn thành Bài tập mở rộng C (`docs/advanced/README.md`) |

## 3. Grounding và an toàn

- **Bắt buộc gọi tool**: System prompt (`src/voice_agent/prompts.py`) yêu cầu LLM luôn gọi `search_knowledge` cho mọi câu hỏi kiến thức và chỉ được phép dùng dữ liệu từ kết quả trả về.
- **Từ chối an toàn khi ngoài phạm vi**: Khi `search_knowledge` trả về `found=false` (điểm khớp `< 0.2`), bot trả lời chuẩn: *"Xin lỗi, mình chưa có thông tin này trong tài liệu."* và gợi ý chủ đề khác.
- **Tối ưu cho giọng nói**: Cấm markdown, emoji, bảng biểu, gạch đầu dòng; giới hạn tối đa 3 câu ngắn, số đọc tự nhiên.
- **Bảo mật dữ liệu**: API key chỉ lưu trong `.env` (đã nằm trong `.gitignore`), không lưu file ghi âm, `logs/*.jsonl` không commit lên Git.

## 4. Thí nghiệm tuning

Thực nghiệm đo trực tiếp bằng API thực tế trên cùng 4 câu hỏi đại diện (`Q0` giờ đóng cửa, `Q3` tiền điện nước, `Q5` mất thẻ từ, `Q15` giá vàng ngoài phạm vi) với 4 cấu hình khác nhau (cùng bộ âm thanh đầu vào tiếng Việt):

| Cấu hình | STT | LLM | `temp` / `max_tokens` | `VAD_STOP_SECS` | STT TB (ms) | LLM + Tool TB (ms) | TTS TB (ms) | Tổng E2E TB (ms) | Độ ổn định tool & nhận xét |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **C1 (Baseline)** | `whisper-large-v3` | `openai/gpt-oss-120b` | `0.3` / `512` | `0.40` | 382.8 | 1155.8 | 1703.7 | **3642.3** | 4/4 đúng, nhưng STT chậm và VAD chờ lâu |
| **C2 (Turbo STT)** | `whisper-large-v3-turbo` | `openai/gpt-oss-120b` | `0.2` / `512` | `0.25` | 309.1 | 1028.0 | 1550.0 | **3137.2** | 4/4 đúng, giảm 505 ms (-13.9%) so với C1 |
| **C3 (gTTS)** | `whisper-large-v3-turbo` | `openai/gpt-oss-20b` | `0.2` / `512` | `0.25` | 285.2 | 1095.0 | 1276.3 (gTTS) | **2906.5** | 4/4 đúng, giảm 20.2% so với C1, nhưng gTTS không streaming |
| **C4 (Qwen3.8)** | `whisper-large-v3-turbo` | `qwen/qwen3.8-27b` | `0.2` / `512` | `0.25` | 409.0 | 804.6 | 1248.8 (gTTS) | **2712.4** | **Loại**: lỗi HTTP 400 ở Q3 do LLM tự bịa tên tool `search_kho`, bỏ qua tool ở Q15 |
| **C5 (Chốt — Cartesia Sonic-3)** | `whisper-large-v3-turbo` + `STT_PROMPT` | `openai/gpt-oss-20b` | `0.2` / `512` | `0.25` | 391.1 | 1139.4 | **408.5** (Sonic-3 TTFA) | **2189.0** | **4/4 đúng**, giảm **39.9%** tổng E2E so với C1 (TTFA giảm **68%** so với gTTS), giọng Việt tự nhiên |

### Kết luận chọn cấu hình C5

1. **Giảm 39.9% tổng độ trễ** so với baseline C1 (từ `3.64 s` xuống **`2.19 s`**) và giảm **68%** thời gian chờ âm thanh đầu tiên (TTS TTFA `408.5 ms`, nhanh nhất `189.1 ms` ở Q15) nhờ chuyển từ `gTTS` non-streaming sang **Cartesia `sonic-3`** streaming kèm `GenerationConfig(speed=1.0, emotion="content")`.
2. **Độ tin cậy tool calling 100%**: Dù C4 (`qwen/qwen3.8-27b`) có LLM latency thấp hơn, mô hình này bịa tên hàm tiếng Việt (`search_kho` thay vì `search_knowledge`) gây lỗi 400. C5 (`openai/gpt-oss-20b`) gọi đúng schema 100%.
3. **Sửa triệt để lỗi đồng âm STT tiếng Việt**: Bổ sung `STT_PROMPT` (từ vựng ký túc xá) + `temperature=0.0` giúp sửa **3/3** lỗi đồng âm (*giặt giấy → giặt sấy*, *biêu phẩm → bưu phẩm*, *bàn rau → bàn giao*) về 100% chính xác.
4. **Phát hiện thực nghiệm về `max_tokens`**: Với dòng mô hình có reasoning nội bộ (`gpt-oss-*`), đặt `LLM_MAX_TOKENS=250` có thể làm cạn token trước khi sinh câu trả lời; tăng lên `512` (và `reasoning_effort=low`) khắc phục triệt để tình trạng trả lời rỗng.

## 5. Chính sách xử lý sự cố (Failure Policy)

| Tình huống sự cố | Cơ chế phát hiện | Hành vi của hệ thống |
| --- | --- | --- |
| Câu hỏi ngoài phạm vi KB | `search_knowledge` trả về `found=false` (`score < 0.2`) | Từ chối lịch sự theo mẫu cố định, không bịa thông tin |
| STT nghe sai nhẹ (đồng âm tiếng Việt) | Unigram + bigram IDF matching chịu nhiễu | Nếu khớp đủ từ khóa vẫn trả lời đúng; nếu câu quá mơ hồ bot hỏi lại 1 câu ngắn |
| Người dùng ngắt lời (barge-in) | Silero VAD phát hiện giọng nói khi bot đang phát | `ALLOW_INTERRUPTIONS=true` ngắt luồng TTS ngay lập tức và tiếp nhận lượt mới |
| Lỗi kết nối / timeout API | Ngoại lệ HTTP/WebSocket trong Pipecat service | Ghi log chi tiết lỗi, giữ pipeline không crash toàn tiến trình |
| Thiếu hoặc sai API key / cấu hình | `voice-agent check --online` và `AgentConfig.validate()` | Báo toàn bộ lỗi cấu hình trước khi khởi động server |

## 6. Bài tập mở rộng đã hoàn thành (Bonus C — Đo độ trễ tự động)

Triển khai đầy đủ mục **C** trong `docs/advanced/README.md`:

- **`src/voice_agent/latency.py`**: Cài đặt `TurnLatencyObserver(BaseObserver)` đo tự động khoảng thời gian từ `UserStoppedSpeakingFrame` đến `BotStartedSpeakingFrame` (lọc `first_push=True`), lưu mẫu vào `samples_ms` và ghi bản ghi `role="metric", latency_ms=<ms>` vào `TranscriptLogger`.
- **Tích hợp pipeline**: Gắn `TurnLatencyObserver` vào `PipelineWorker(..., observers=[latency_observer])` trong `src/voice_agent/bot.py`.
- **Lệnh CLI mới**: `voice-agent latency logs/transcript-*.jsonl` tổng hợp `min`, `p50` (median), `mean`, `p95`, `max` trên một hoặc nhiều file transcript JSONL.
- **Kiểm thử tự động**: Bổ sung 5 unit test mới trong `tests/test_latency.py` (tổng cộng **58/58 tests pass**).

## 7. Tái lập môi trường

- **Môi trường đã kiểm chứng**: Windows 11, Python `3.13.5`, `pipecat-ai 1.18.0`, `uv`, trình duyệt Chrome/Edge.
- **Các bước tái lập**:

```powershell
uv venv .venv --python 3.13
uv pip install --python .venv\Scripts\python.exe -e ".[dev]"
Copy-Item .env.example .env
# Điền GROQ_API_KEY / OPENAI_API_KEY vào .env
.\.venv\Scriptsoice-agent.exe check --online
.\.venv\Scriptsoice-agent.exe eval
.\.venv\Scriptsoice-agent.exe latency logs/transcript-eval-20261212.jsonl
.\.venv\Scriptsuff.exe check .
.\.venv\Scripts\pytest.exe -q
.\.venv\Scriptsoice-agent.exe run
```
