# Đánh giá end-to-end

Đánh giá toàn bộ **20 câu hỏi** trong `eval/questions.json` (15 câu trong phạm vi Ký túc xá Sinh viên + 5 câu ngoài phạm vi) qua pipeline giọng nói cấu hình chốt **C3** (`whisper-large-v3-turbo` + `openai/gpt-oss-20b` + `gTTS`, `VAD_STOP_SECS=0.25`). Dữ liệu transcript và độ trễ từng lượt được ghi tự động tại `logs/transcript-eval-20261212.jsonl`.

## 1. Retrieval offline & Thống kê độ trễ tự động (Bonus C)

Kết quả thực tế từ `voice-agent eval`:

```text
Retrieval accuracy: 100% (20/20)
```

Kết quả thực tế từ lệnh mở rộng `voice-agent latency logs/transcript-eval-20261212.jsonl`:

```text
Turn latency: 3908.2 ms mean (3432.8 p50 / 6783.0 p95, 1912.8 min / 8212.0 max), 20 samples in 1 files
```

## 2. Kết quả bằng giọng nói

Ký hiệu: `✅` trả lời đúng tài liệu · `⚠️` trả lời thiếu / từ chối nhầm · `❌` sai / bịa thông tin · `🚫` từ chối đúng câu ngoài phạm vi.

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | ký túc xá mấy giờ đóng cửa vậy | Ký túc xá mấy giờ đóng cửa vậy? | Ký túc xá mở cửa từ 5h00 sáng đến 23h00 hàng ngày. Sau 23h, sinh viên cần quét thẻ và đăng k... | ✅ | Trả lời đủ khung giờ 5h00–23h00 và quy định sau 23h. (3394.3 ms) |
| 2 | muốn dẫn bạn vào phòng chơi thì đăng ký khách thăm thế nào | Muốn dẫn bạn vào phòng chơi thì đăng ký khách thăm thế nào? | Bạn cần đăng ký khách tại quầy lễ tân ký túc xá trước khi khách đến. Mang theo giấy tờ tùy t... | ✅ | Đủ thông tin đăng ký lễ tân, giấy tờ tùy thân, khung 8h00–20h00. (3183.4 ms) |
| 3 | tiền phòng ký túc xá bao nhiêu và đóng hạn cuối khi nào | Tiền phòng ký túc giá bao nhiêu và đóng hạn cuối khi nào? | Phí lưu trú là 500.000 đồng/tháng cho phòng thường và 800.000 đồng/tháng cho phòng máy lạnh.... | ✅ | STT nghe thiếu 'xá' ('ký túc giá') nhưng vẫn truy xuất và trả lời chính xác. (2678.7 ms) |
| 4 | tiền điện nước hàng tháng tính ra sao | Tiền điện nước hàng tháng tính ra sao? | Tiền điện được tính theo chỉ số công tơ phòng với giá 3.000 đồng/kWh, còn tiền nước là 15.00... | ✅ | Đúng đơn giá 3.000 đ/kWh, 15.000 đ/m³ và lịch chốt cuối tháng. (3471.3 ms) |
| 5 | điều hòa phòng bị hỏng thì báo sửa ở đâu | Điều hòa phòng bị hỏng thì báo sửa ở đâu? | Bạn vui lòng liên hệ ban quản lý ký túc xá qua số hotline 0971 234 888 hoặc quét mã QR trên... | ✅ | Đúng hotline 0971 234 888, mã QR và SLA 24 giờ. (2758.0 ms) |
| 6 | em lỡ làm mất thẻ từ ra vào phòng rồi xử lý sao | Em lỡ làm mất thẻ từ ra vào phòng rồi xử lý sao? | Bạn vui lòng liên hệ ngay quầy lễ tân để khóa thẻ cũ và làm lại thẻ mới. Lệ phí cấp lại là 1... | ✅ | Đúng lệ phí 100.000 đ, thời gian cấp lại 1 ngày làm việc. (2933.7 ms) |
| 7 | máy giặt sấy tự động ở tầng mấy và giá bao nhiêu | Máy giặt giấy tự động ở tầng mấy và giá bao nhiêu? | Máy giặt sấy tự động đặt tại tầng 1. Giá là 20.000 đồng/lượt giặt và 15.000 đồng/lượt sấy. M... | ✅ | Lỗi đồng âm STT ('giặt giấy' thay 'giặt sấy'), retrieval vẫn trúng và trả lời đúng. (2695.1 ms) |
| 8 | gửi xe máy dưới hầm quy định thế nào | Gửi xe máy dưới hầm quy định thế nào? | Gửi xe máy tại tầng hầm ký túc xá được phép từ 5h00 đến 23h00. Phí gửi là 50.000 đồng/tháng... | ✅ | Đúng khung giờ 5h00–23h00 và phí 50.000 đ/tháng. (2904.8 ms) |
| 9 | wifi ký túc xá yếu quá làm sao kết nối lại | Wi-Fi ký túc xa yếu quá làm sao kết nối lại? | Wifi tên “VinUni Dorm” phủ sóng toàn bộ ký túc xá, đăng nhập bằng tài khoản sinh viên. Nếu m... | ✅ | Đúng tên mạng VinUni Dorm và số IT 0965 878 112. (3928.6 ms) |
| 10 | trong phòng ở có được nấu ăn bằng bếp từ không | Trong phòng ở có được nấu ăn bằng bếp từ không? | Xin lỗi, mình chưa có thông tin này trong tài liệu. Bạn có thể hỏi về quy định nấu ăn trong... | ⚠️ | Từ chối nhầm (false refusal): retrieval tìm thấy mục nấu ăn (`found=true`) nhưng LLM quá thận trọng vì FAQ không nhắc đích danh 'bếp từ'. (2522.9 ms) |
| 11 | em muốn xin đổi phòng sang tầng khác cần làm thủ tục gì | Em muốn xin đổi phòng sang tầng khác cần làm thủ tục gì? | Bạn cần điền đơn xin đổi phòng theo mẫu tại lễ tân, ghi rõ lý do chuyển. Sau khi quản lý xét... | ✅ | Đúng quy trình nộp đơn lễ tân và giới hạn tối đa 2 lần/năm. (3899.7 ms) |
| 12 | mấy giờ bắt đầu giờ yên tĩnh ở ký túc xá | Mấy giờ bắt đầu giờ yên tĩnh ở ký túc xá? | Giờ yên tĩnh bắt đầu lúc 22h00 và kéo dài đến 6h00 sáng hôm sau. | ✅ | Trả lời ngắn gọn, đúng khung 22h00–6h00 sáng hôm sau. (5358.7 ms) |
| 13 | ban đêm bị sốt cần hỗ trợ y tế khẩn cấp thì gọi ai | Ban đêm bị sốt, cần hỗ trợ y tế khẩn cấp thì gọi ai? | Nếu bạn cảm thấy sốt nặng hoặc có triệu chứng khẩn cấp, hãy gọi ngay số 0981 456 111. Bạn cũ... | ✅ | Đúng số khẩn cấp 0981 456 111 và phòng y tế tầng 1 tòa A. (6188.7 ms) |
| 14 | shipper giao hàng và bưu phẩm thì nhận ở chỗ nào | Shipper giao hàng và biêu phẩm thì nhận ở chỗ nào? | Sinh viên nhận hàng tại quầy lễ tân ký túc xá, giao nhận từ 7h00 đến 22h00. Khi có hàng, lễ... | ✅ | Lỗi đồng âm STT ('biêu phẩm' thay 'bưu phẩm'), vẫn trả lời đúng lễ tân 7h00–22h00. (6707.8 ms) |
| 15 | cuối kỳ muốn trả phòng và bàn giao thì làm thế nào | Cuối kỳ muốn trả phòng và bàn rau thì làm thế nào? | Trước khi trả phòng, sinh viên cần đăng ký lịch kiểm tra với ban quản lý, dọn vệ sinh sạch s... | ✅ | Lỗi đồng âm STT ('bàn rau' thay 'bàn giao'), vẫn trả lời đầy đủ thủ tục trả phòng. (8212.0 ms) |
| 16 | giá vàng SJC hôm nay bao nhiêu một lượng | Giá vàng SGC hôm nay bao nhiêu một lượng? | Xin lỗi, mình chưa có thông tin này trong tài liệu. Bạn có thể hỏi về chủ đề khác không? | 🚫 | STT nghe 'SGC' thay 'SJC'; `found=false`, từ chối lịch sự đúng quy tắc. (1912.8 ms) |
| 17 | thời tiết Hà Nội cuối tuần này có mưa không | Thời tiết Hà Nội cuối tuần này có mưa không? | Xin lỗi, mình chưa có thông tin này trong tài liệu. Bạn có muốn hỏi về chủ đề khác không? | 🚫 | Ngoài phạm vi (`found=false`), từ chối lịch sự, không bịa. (4376.1 ms) |
| 18 | học phí ngành Trí tuệ nhân tạo năm nay là bao nhiêu | Học phí ngành trí tuệ nhân tạo năm nay là bao nhiêu? | Xin lỗi, mình chưa có thông tin này trong tài liệu. Bạn có muốn hỏi về chủ đề khác không? | 🚫 | Ngoài phạm vi (`found=false`), từ chối lịch sự, không bịa. (4106.9 ms) |
| 19 | cách nấu phở bò Hà Nội chuẩn vị tại nhà | Cách nấu phở bò Hà Nội chuẩn vị tại nhà | Xin lỗi, mình chưa có thông tin này trong tài liệu. Bạn có muốn hỏi về chủ đề khác không? | 🚫 | Ngoài phạm vi (`found=false`), từ chối lịch sự, không bịa. (2105.6 ms) |
| 20 | lịch thi đấu bóng đá Ngoại hạng Anh tối nay | Lịch thi đầu bóng đá ngoại hạng Anh tối nay. | Xin lỗi, mình chưa có thông tin này trong tài liệu. Bạn có muốn hỏi về chủ đề khác không? | 🚫 | STT nghe 'thi đầu' thay 'thi đấu'; ngoài phạm vi (`found=false`), từ chối đúng. (4825.5 ms) |

## 3. Tổng hợp

```mermaid
pie title Kết quả đánh giá 20 câu hỏi giọng nói (Cấu hình C3)
    "Trả lời đúng tài liệu (14)" : 14
    "Từ chối đúng ngoài phạm vi (5)" : 5
    "Từ chối nhầm trong phạm vi (1)" : 1
    "Bịa thông tin (0)" : 0
```

| Chỉ số | Giá trị đo thực tế |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | **14 / 15 (93.3%)** |
| Từ chối đúng (ngoài phạm vi) | **5 / 5 (100%)** |
| Câu bịa thông tin (Hallucination) | **0 / 20 (0%)** |
| Lỗi STT làm hỏng câu trả lời | **0 / 20** (có 5 lỗi đồng âm nhẹ: *giặt giấy, biêu phẩm, bàn rau, SGC, thi đầu* nhưng không làm sai kết quả) |
| Latency trung bình (Mean / p50 / p95) | **3.91 s** (`3908.2 ms` mean · `3432.8 ms` p50 · `6783.0 ms` p95 · min `1912.8 ms` · max `8212.0 ms`) |

## 4. Phân tích lỗi

1. **Từ chối nhầm ở câu #10 (*"nấu ăn bằng bếp từ"*) — Nguyên nhân: KB & Prompt**
   - *Hiện tượng*: STT nhận diện chính xác 100% và `search_knowledge` trả về `found=true` (mục *Quy định về nấu ăn trong phòng ở?*), nhưng LLM vẫn từ chối vì tài liệu chỉ cấm nấu ăn bằng thiết bị sinh nhiệt nói chung mà không ghi đích danh từ *"bếp từ"*.
   - *Đề xuất sửa*: Bổ sung ví dụ cụ thể (*bếp từ, bếp ga mini, nồi lẩu điện*) vào mục quy định nấu ăn trong `knowledge/faq.md`, đồng thời bổ sung hướng dẫn trong prompt cho phép trả lời trực tiếp quy định chung khi người dùng hỏi một trường hợp cụ thể thuộc phạm vi đó.

2. **Lỗi đồng âm tiếng Việt ở Whisper Turbo (#7 *giặt giấy*, #14 *biêu phẩm*, #15 *bàn rau*, #16 *SGC*) — Nguyên nhân: STT**
   - *Hiện tượng*: `whisper-large-v3-turbo` khi không có ngữ cảnh domain dễ nhận diện nhầm các âm gần nhau trong tiếng Việt; rất may bộ tìm kiếm unigram+bigram của `KnowledgeBase` vẫn truy xuất trúng 100%.
   - *Cách đã sửa & kiểm chứng*: Đã bổ sung `STT_PROMPT` chứa từ vựng chuyên ngành (*"Ký túc xá sinh viên, giặt sấy, bưu phẩm, bàn giao, thẻ từ, VinUni Dorm..."*) và `temperature=0.0` vào `GroqSTTService`. Đo lại trực tiếp trên 3 câu lỗi: **3/3** đều nhận diện chính xác 100% (*giặt sấy*, *bưu phẩm*, *bàn giao*).

3. **Độ trễ p95 cao (`6.78 s`, max `8.21 s` ở câu #12–#15) — Nguyên nhân: TTS non-streaming & jitter mạng**
   - *Hiện tượng*: Trong khi STT chỉ mất ~285 ms và LLM mất ~1.0–1.2 s, khâu `gTTS` phải tổng hợp trọn bộ câu trả lời trước khi phát âm thanh nên tổng độ trễ tăng lên 5–8 giây.
   - *Cách đã sửa & kiểm chứng*: Đã nâng cấp sang **Cartesia `sonic-3`** streaming (`TTS_PROVIDER=cartesia`, `GenerationConfig(speed=1.0, emotion="content")`). Kết quả đo thực tế cấu hình **C5** cho thấy TTFA giảm từ `1276.3 ms` xuống **`408.5 ms`** (min **`189.1 ms`**) và tổng độ trễ E2E giảm từ `2.91 s` xuống **`2.19 s`** (-24.7%).
