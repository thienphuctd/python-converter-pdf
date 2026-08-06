import os
import json
import google.generativeai as genai

# -------------------------------------------------------------
# BƯỚC 1: CẤU HÌNH GEMINI API KEY
# -------------------------------------------------------------
# Khuyên dùng: Đặt API Key trong biến môi trường GEMINI_API_KEY
# Hoặc điền trực tiếp API Key của bạn vào chuỗi bên dưới (chỉ dùng khi test)
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("Lỗi: Không tìm thấy GEMINI_API_KEY trong biến môi trường!")

genai.configure(api_key=API_KEY)


def convert_pdf_to_json(pdf_path: str, output_json_path: str = "result.json"):
    """
    Hàm nhận vào đường dẫn file PDF, gửi lên Gemini 1.5 Flash để phân tích
    và xuất ra file JSON chứa thông tin trích xuất chuẩn cấu trúc.
    """
    if not os.path.exists(pdf_path):
        print(f"❌ Lỗi: Không tìm thấy file PDF tại đường dẫn '{pdf_path}'")
        return

    print(f"📤 Đang tải file '{pdf_path}' lên Gemini API...")
    
    # Upload file PDF lên Gemini Files API (hỗ trợ đọc trực tiếp PDF)
    uploaded_file = genai.upload_file(pdf_path, mime_type="application/pdf")
    print(f"✅ Tải lên thành công! ID file: {uploaded_file.name}")

    # -------------------------------------------------------------
    # BƯỚC 2: THIẾT LẬP MODEL VÀ CONTEXT (SYSTEM INSTRUCTION)
    # -------------------------------------------------------------
    system_instruction = (
        "Bạn là một chuyên gia xử lý và trích xuất dữ liệu từ tài liệu PDF. "
        "Nhiệm vụ của bạn là đọc kĩ file PDF được cung cấp và chuyển đổi nội dung "
        "thành cấu trúc dữ liệu JSON chính xác, không bỏ sót các thông tin quan trọng."
    )

    # Khởi tạo mô hình Gemini 1.5 Flash
    model = genai.GenerativeModel(
        model_name="gemini-1.5-flash",
        generation_config={
            "temperature": 0.1,  # Đặt nhiệt độ thấp để dữ liệu đầu ra chính xác, không sáng tạo tùy tiện
            "response_mime_type": "application/json"  # Ép Gemini trả về dạng JSON chuẩn
        },
        system_instruction=system_instruction
    )

    # -------------------------------------------------------------
    # BƯỚC 3: SOẠN PROMPT YÊU CẦU TRÍCH XUẤT DỮ LIỆU
    # -------------------------------------------------------------
    prompt = """
    Hãy đọc và trích xuất toàn bộ dữ liệu trong file PDF này thành định dạng JSON với các trường thông tin sau:
    {
        "title": "Tiêu đề của tài liệu hoặc tên loại hóa đơn/văn bản",
        "document_date": "Ngày tháng năm phát hành (nếu có)",
        "author_or_org": "Tên tác giả, cơ quan, hoặc công ty phát hành",
        "summary": "Tóm tắt ngắn gọn nội dung tài liệu (2-3 câu)",
        "key_contents": ["Danh sách các điểm chính, điều khoản, hoặc các mặt hàng"],
        "total_amount": "Tổng tiền (nếu là hóa đơn/chứng từ, nếu không có thì ghi null)"
    }
    """

    print("🤖 AI đang đọc và phân tích PDF...")
    try:
        # Gửi request gồm file PDF và prompt câu lệnh
        response = model.generate_content([uploaded_file, prompt])

        # Giải mã kết quả JSON từ AI
        extracted_data = json.loads(response.text)

        # Lưu kết quả ra file JSON
        with open(output_json_path, "w", encoding="utf-8") as f:
            json.dump(extracted_data, f, ensure_ascii=False, indent=4)

        print("\n" + "="*50)
        print(f"🎉 TRÍCH XUẤT THÀNH CÔNG! Kết quả đã lưu tại: {output_json_path}")
        print("="*50)
        print(json.dumps(extracted_data, ensure_ascii=False, indent=2))

    except Exception as e:
        print(f"❌ Có lỗi xảy ra trong quá trình xử lý: {e}")

    finally:
        # Xóa file tạm trên bộ nhớ cloud của Gemini để dọn dẹp
        print("\n🧹 Đang xóa file tạm trên Gemini Cloud...")
        genai.delete_file(uploaded_file.name)
        print("Done!")


if __name__ == "__main__":
    # Đổi tên file 'sample.pdf' thành file PDF thực tế có trên máy của bạn
    file_pdf_mau = "sample.pdf"
    
    # Nếu chưa có file sample.pdf, thông báo cho người dùng
    if not os.path.exists(file_pdf_mau):
        print(f"⚠️ Hãy chuẩn bị một file '{file_pdf_mau}' trong cùng thư mục để chạy thử nhé!")
    else:
        convert_pdf_to_json(pdf_path=file_pdf_mau, output_json_path="output_result.json")
