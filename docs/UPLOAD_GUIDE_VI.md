# Hướng dẫn hoàn thiện Viet-LLM-Bench trên GitHub và Zenodo

Repository hiện là **Private** và đã có code/documentation. Bộ dữ liệu và bản thảo PDF/LaTeX được chuẩn bị riêng trong gói `VietLLMBench_GitHub_Repository_v0.1.0.zip`.

## Upload những file còn thiếu

1. Tải ZIP từ cuộc trò chuyện ChatGPT và giải nén trên máy.
2. Truy cập `https://github.com/hanh3304/Viet-LLM-Bench` rồi chọn **Add file → Upload files**.
3. Đưa các file còn thiếu trong `data/`, `results/`, `paper/` và hình/LaTeX vào đúng đường dẫn; không tạo thư mục gốc lồng `Viet-LLM-Bench/Viet-LLM-Bench`.
4. Không ghi đè các file metadata đã được chỉnh khi không cần; xem phần Differences trên GitHub trước khi commit.
5. Kiểm tra `python scripts/validate_data.py` và `python scripts/reproduce_hypotheses.py`. Chỉ sau khi đủ dataset, code và rights review mới sửa README từ `pending upload` sang `available`.

## Công khai

Đọc `docs/PUBLIC_RELEASE_REVIEW.md` và `docs/LICENSE_AND_RIGHTS.md`. Xác nhận nguồn gốc prompt, quyền chia sẻ câu trả lời DeepSeek/Qwen và giấy phép. Sau đó mới bật Public.

## Zenodo

Nếu cần trích dẫn **bộ dữ liệu**, chọn Zenodo **Dataset** và tải gói `VietLLMBench_Zenodo_Dataset_v0.1.0.zip`; dùng thông tin từ `docs/ZENODO_METADATA.md`. Nếu muốn lưu snapshot toàn repository, sử dụng GitHub–Zenodo integration với một GitHub Release sau khi kho công khai. Không công bố hai DOI trùng lặp cho cùng bộ dữ liệu mà không giải thích quan hệ giữa chúng.

Đừng điền DOI hoặc arXiv identifier trước khi thực sự được cấp.
