import os
from telethon.sync import TelegramClient, events
import re

# Lấy thông tin từ biến môi trường
api_id = int(os.getenv("API_ID"))  # API_ID từ biến môi trường
api_hash = os.getenv("API_HASH")  # API_HASH từ biến môi trường
source_group = os.getenv("SOURCE_GROUP")  # Nhóm nguồn
destination_group = os.getenv("DESTINATION_GROUP")  # Nhóm đích

# Kết nối với tài khoản Telegram
client = TelegramClient('user', api_id, api_hash)

# Biến đếm số lượng tin nhắn
message_count = 0

def add_https_to_links(text):
    """Thêm https:// trước các liên kết bắt đầu bằng s.shopee.vn"""
    return re.sub(r'\bs\.shopee\.vn', r'https://s.shopee.vn', text)

@client.on(events.NewMessage(chats=source_group))  # Lắng nghe tin nhắn từ nhóm nguồn
async def forward_message(event):
    global message_count
    try:
        # Lấy nội dung tin nhắn
        message = event.message

        # Xử lý nội dung tin nhắn: thêm https:// vào liên kết
        if message.text:
            modified_text = add_https_to_links(message.text)  # Thêm https:// vào link

            # Gửi tin nhắn đã chỉnh sửa
            await client.send_message(destination_group, modified_text)
            print(f"Đã chuyển tiếp tin nhắn: {modified_text}")
        else:
            print("Tin nhắn không chứa văn bản.")
    except Exception as e:
        print(f"Lỗi khi chuyển tiếp tin nhắn: {e}")

# Bắt đầu lắng nghe
print("Đang lắng nghe tin nhắn...")
client.start()
client.run_until_disconnected()
