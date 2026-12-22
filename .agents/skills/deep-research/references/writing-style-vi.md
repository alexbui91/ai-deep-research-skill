# Quy tắc viết & biên tập báo cáo tiếng Việt (Vietnamese Academic Style Guide)

Tổng hợp từ `reference_repos/vietnamese-humanizer/` (`humanizer-vi`, `translationese-cleaner-vi`, `style-guide-vi` phần `technical-writing.md` và `registers.md`) cùng hướng dẫn viết tiếng Việt trong `/Volumes/Alex/agent_skills/codex/slide-skill/references/vietnamese-writing.md`.

---

## 1. Nguyên tắc bảo toàn & đăng ký học thuật (`Học thuật` + `technical`)

- **Bảo toàn tuyệt đối dữ kiện:** Giữ nguyên số liệu, đơn vị, mốc thời gian, công thức LaTeX (`$...$`, `$$...$$`), trích dẫn, URL, tên riêng, tên hội nghị/tạp chí, tên mô hình, code và identifier (`AP50:95`, `LoRA`, `NeurIPS`, `IEEE TPAMI`, `oMath`). Không thay đổi mức độ chắc chắn (`có thể`, `cho thấy`, `chưa đủ bằng chứng`) trong quá trình biên tập.
- **Loại bỏ metadata trích dẫn trong ngoặc khỏi văn xuôi báo cáo:** Xóa bỏ toàn bộ thông tin dạng `(accessed 2026-12-18, confidence: High, tier: Primary-PeerReviewed)` hoặc `reading_depth: abstract-only` trong các đoạn văn của `report.md`; chỉ giữ liên kết gọn `[FirstAuthor et al. (Year, Venue/Preprint)](url)`. Lưu metadata kiểm chứng này trong `notes/*.md`, mục tài liệu tham khảo có chú giải (`*(Tier | Confidence)*`) và các hộp cảnh báo riêng khi cần.
- **Văn phong học thuật chuẩn mực:** Khách quan, chính xác, giữ nguyên hedge và điều kiện đo (`trên tập thử nghiệm X`, `với ngân sách 24 GB VRAM`). Áp dụng **nói giảm, nói tránh** trong học thuật: tránh ẩn dụ giật gân hoặc nặng nề (*sống/chết*, *hiểm họa*, *cạm bẫy*, *nguy hiểm chết người*); thay bằng *tồn tại / ngừng hoạt động*, *lỗi thường gặp*, *rủi ro*, *hạn chế*.
- **Độ sâu chuyên môn:** Viết cho người đọc là kỹ sư/nhà nghiên cứu AI/ML; bỏ qua định nghĩa giáo trình cơ bản (IoU, FPN, self-attention) để tập trung vào cơ chế, hàm mất mát, inductive bias, chi phí tính toán và giới hạn thực nghiệm.

---

## 2. Chống văn dịch sát (Anti-Translationese) & AI Slop

Không dịch từng chữ từ tài liệu tiếng Anh; đặt câu hỏi *"một giảng viên/nhà nghiên cứu AI người Việt sẽ diễn đạt ý này thế nào cho gãy gọn?"*

1. **Tái cấu trúc Đề – Thuyết:** Tránh giữ nguyên trật tự SVO tiếng Anh hoặc bị động gượng (`được thực hiện bởi...`, chủ ngữ vô tri `phương pháp này cho phép...` lặp liên tục). Đưa chủ thể và động từ chính lên vị trí tự nhiên.
2. **Gọt các cấu trúc dịch máy và rào đón AI:**
   - Tránh `đóng vai trò quan trọng/then chốt trong việc...`, `một sự + danh từ` (`một sự cải thiện đáng kể` → `cải thiện đáng kể`), `một cách + tính từ` (`một cách hiệu quả` → dùng động từ/bổ ngữ trực tiếp), `rằng` thừa, chuỗi sở hữu `của … của …`.
   - Tránh đuôi phân từ tiếng Anh dịch sát thành `, qua đó góp phần…` hoặc `, từ đó mở ra…` lặp ở cuối đoạn.
   - Tránh chuỗi liên từ sách giáo khoa lặp đều (`Ngoài ra, … Bên cạnh đó, … Hơn nữa, …`) và lối viết đối lập giả (`không chỉ… mà còn…`, `không phải A mà là B`) khi câu trực tiếp rõ hơn.
   - Không kết bài bằng câu khen chung chung (*"Tương lai của lĩnh vực này rất hứa hẹn"*); kết bằng nút thắt kỹ thuật hoặc hướng kiểm chứng cụ thể.
   - Không dùng các lối diễn đạt khẩu ngữ hoặc dịch thô (*giải phẫu* → *phân tích*; tránh dùng *chốt*, *cầu nối* — dùng *tổng kết*, *liên hệ*).
3. **Chạy một lượt rà soát:** Chỉ biên tập một lượt sau khi tổng hợp xong để tránh trôi thuật ngữ. Có thể kiểm tra thêm bằng linter của `reference_repos/vietnamese-humanizer` khi cần.

---

## 3. Thuật ngữ, động từ đầy đủ & viết hoa (Nghị định 30/2020/NĐ-CP)

- **Giải thích thuật ngữ một lần, dùng nhất quán:** Với thuật ngữ tiếng Anh chưa có bản dịch phổ thông, chú thích trong ngoặc ở lần xuất hiện đầu tiên (`thiên kiến quy nạp (inductive bias)`), sau đó dùng thống nhất một dạng suốt báo cáo. Giữ nguyên thuật ngữ chuyên ngành đã quen dùng trong cộng đồng AI Việt Nam khi dịch gượng sẽ tối nghĩa (`transformer`, `prompt`, `token`, `benchmark`, `fine-tuning`, `zero-shot`, `diffusion`, `VLA`).
- **Dùng động từ đầy đủ, tự nhiên:** Không cắt cụt động từ theo văn nói trong tiêu đề, nhãn bảng hoặc mô tả quy trình:
  - Dùng `cài đặt`, `xóa bỏ`, `so sánh`, `chỉnh sửa`, `bổ sung`, `kiểm thử / chạy thử`, `sao chép`, `tìm kiếm`, `tải xuống`, `thay đổi / chuyển đổi`, `kiểm tra`, `suy ra` — tránh `cài`, `xóa`, `so`, `sửa`, `thêm`, `thử`, `kiểm`, `suy`.
- **Cấm cụm `"Từ … đến …"` trong tiêu đề và chuyển ý:** Thay bằng `"Liên hệ giữa … và …"` hoặc nêu trực tiếp phạm vi (`giai đoạn 2024–2026`, `liên hệ giữa bài toán thực tế và mô hình học sâu`).
- **Quy tắc viết hoa (Phụ lục II, Nghị định 30/2020/NĐ-CP):**
  - **Không dùng Title Case tiếng Anh cho tiêu đề và ô bảng tiếng Việt.** Chỉ viết hoa chữ cái đầu câu/tiêu đề, tên riêng và từ viết tắt.
    - Đúng: `Phân tích xu hướng giai đoạn 2024–2026`, `Tổng kết khoảng trống nghiên cứu`
    - Sai: `Phân Tích Xu Hướng Giai Đoạn 2024–2026`
  - **Sau dấu hai chấm (`:`):** Phần tiếp nối cùng câu viết thường (`Giới hạn: chưa đo độ trễ trên Jetson Orin.`); chỉ viết hoa sau dấu hai chấm khi là trích dẫn trực tiếp hoặc câu độc lập mới.
  - **Thành phần nhạy chữ hoa/thường:** Giữ nguyên chữ hoa/thường của tên riêng, tên hội nghị/tạp chí, ký hiệu toán, hàm API, tên file, URL (`NeurIPS`, `CVPR`, `EMNLP`, `IEEE TPAMI`, `OpenReview`, `SKILL.md`, `batch_size`). Nếu identifier chữ thường đứng đầu dòng, thêm từ dẫn (`Tham số batch_size...`).
- **Định dạng Markdown:** Giữ cấp heading tuần tự (`H1` → `H2` → `H3`), không bôi đậm tràn lan mọi từ khóa, dùng văn xuôi làm chủ đạo kết hợp bảng so sánh chuẩn và danh sách có cấu trúc cho mục phân tích 5 phần của từng tầng mô hình / bối cảnh bài toán.
- **Chú thích hình và độ chính xác số liệu trên biểu đồ:** Văn bản thay thế (`alt text`) trong `![...]` dùng chữ thường/Unicode (không đặt `$...$` thô). Đặt chú thích in nghiêng ngay dưới ảnh (`*Hình X. ... Nguồn: Hình Y từ [Tác giả và cộng sự (Năm, Hội nghị / arXiv:ID)](url).*`), đối chiếu đúng tiêu đề bài báo gốc và đọc trực tiếp nhãn trục trước khi trích số liệu từ biểu đồ. Nêu rõ phần đã giải quyết một phần so với hạn chế tồn đọng và hướng mở rộng khả thi thay vì kết luận bài toán đã giải quyết xong.
- **Viết khoảng trống nghiên cứu và hướng cải tiến theo chuỗi nhân quả:** Không liệt kê khoảng trống hay hướng phát triển tách rời như danh sách mong muốn chung chung. Luôn suy ra **Khoảng trống nghiên cứu** trực tiếp từ *độ khó cốt lõi và các vấn đề hiện tại* (chỉ rõ cơ chế khiến hệ thống hiện hành vẫn thất bại), đồng thời xây dựng **Hướng cải tiến/mở rộng triển vọng** ngay *trên nền các giải pháp giải quyết một phần hiện có* (nêu rõ mở rộng từ phương pháp nào, khắc phục đúng điểm gãy nào và đi kèm giả định/rủi ro gì).
