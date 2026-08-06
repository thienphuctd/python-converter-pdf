import os
import json
from google import genai
from google.genai import types

# -------------------------------------------------------------
# 1. KIỂM TRA BẢO MẬT API KEY & CHẨN ĐOÁN LỖI
# -------------------------------------------------------------
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("❌ LỖI RẤT LỚN: Không tìm thấy GEMINI_API_KEY trong GitHub Secrets!")
    exit(1)

# Xóa khoảng trắng thừa ở 2 đầu nếu lỡ dán nhầm
api_key = api_key.strip()

# Kiểm tra định dạng Key để chẩn đoán
print(f"🔑 Đã nhận API Key từ GitHub Secrets!")
print(f"📏 Độ dài Key: {len(api_key)} ký tự")
print(f"🔍 Bắt đầu bằng: {api_key[:6]}... | Kết thúc bằng: ...{api_key[-4:]}")

if not api_key.startswith("AIzaSy"):
    print("⚠️ CẢNH BÁO: API Key của Gemini chuẩn luôn bắt đầu bằng chuỗi 'AIzaSy'. Vui lòng kiểm tra lại Key trên Google AI Studio!")

# -------------------------------------------------------------
# 2. HÀM CHUYỂN ĐỔI PDF SANG JSON
# -------------------------------------------------------------
def convert_pdf_to_json(pdf_path: str, output_json_path: str = "output_result.json"):
    if not os.path.exists(pdf_path):
        print(f"❌ Lỗi: Không tìm thấy file '{pdf_path}'")
        return

    try:
        print("🚀 Khởi tạo Google GenAI Client...")
        client = genai.Client(api_key=api_key)

        print(f"📤 Đang tải file '{pdf_path}' lên Gemini API...")
        uploaded_file = client.files.upload(file=pdf_path)
        print(f"✅ Tải lên thành công! File ID: {uploaded_file.name}")

        prompt = """
        Hãy đọc và trích xuất toàn bộ dữ liệu trong file PDF này thành định dạng JSON chuẩn với các trường:
        {
            "title": "Tiêu đề tài liệu / Hóa đơn",
            "document_date": "Ngày phát hành",
            "author_or_org": "Tác giả hoặc cơ quan phát hành",
            "summary": "Tóm tắt nội dung 2-3 câu",
            "key_contents": ["Danh sách nội dung chính"],
            "total_amount": "Tổng tiền nếu có"
        }
        """

        print("🤖 AI đang đọc và xử lý PDF...")
        response = client.models.generate_content(
            model="models/gemini-1.5-flash",
            contents=[uploaded_file, prompt],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.1
            )
        )

        # Lưu kết quả
        with open(output_json_path, "w", encoding="utf-8") as f:
            f.write(response.text)

        print("\n" + "="*50)
        print(f"🎉 TRÍCH XUẤT THÀNH CÔNG! Kết quả đã lưu tại: {output_json_path}")
        print("="*50)

        # Dọn dẹp file trên Cloud
        print("🧹 Đang xóa file tạm trên Cloud...")
        client.files.delete(name=uploaded_file.name)

    except Exception as e:
        print(f"\n❌ LỖI XỬ LÝ: {e}")

if __name__ == "__main__":
    convert_pdf_to_json("sample.pdf")
