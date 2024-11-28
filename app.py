import os
from telethon.sync import TelegramClient, events
import re
import time

# Lấy thông tin từ biến môi trường
api_id = int(os.getenv("API_ID"))  # API_ID từ biến môi trường
api_hash = os.getenv("API_HASH")  # API_HASH từ biến môi trường
source_groups_env = os.getenv("SOURCE_GROUPS")  # Nhóm nguồn từ biến môi trường
destination_group = os.getenv("DESTINATION_GROUP")  # Nhóm đích

# Kiểm tra nếu SOURCE_GROUPS đã được thiết lập
if source_groups_env is None:
    print("Lỗi: SOURCE_GROUPS chưa được thiết lập.")
    exit(1)  # Thoát ứng dụng nếu không có giá trị

# Tách danh sách các nhóm từ biến môi trường, mỗi nhóm cách nhau bằng dấu phẩy
source_groups = source_groups_env.split(",")

# Kết nối với tài khoản Telegram
client = TelegramClient('user', api_id, api_hash)

# Hàm thêm https:// vào các liên kết bắt đầu bằng s.shopee.vn nếu chưa có
def add_https_to_links(text):
    """Thêm https:// trước các liên kết bắt đầu bằng s.shopee.vn nếu chưa có"""
    return re.sub(r'(?<!https://)(\bs\.shopee\.vn)', r'https://\1', text)

def is_even_minute():
    """Kiểm tra nếu thời gian hiện tại là phút chẵn"""
    current_minute = time.localtime().tm_min
    return current_minute % 2 == 0

def contains_disallowed_links(text):
    """Kiểm tra xem tin nhắn có chứa các liên kết t.me hoặc zalo.me không"""
    if re.search(r'https?://(t\.me|zalo\.me|shopee\.ooo)', text):
        return True
    return False

@client.on(events.NewMessage(chats=source_groups))  # Lắng nghe tin nhắn từ nhiều nhóm nguồn
async def forward_message(event):
    try:
        # Lấy nội dung tin nhắn và nhóm gửi tin nhắn
        message = event.message
        group_name = event.chat.title if event.chat else "Unknown"

        # Nếu tin nhắn chứa liên kết t.me hoặc zalo.me, không gửi tin nhắn
        if contains_disallowed_links(message.text):
            print("Tin nhắn chứa liên kết t.me hoặc zalo.me, không được gửi.")
            return  # Dừng xử lý nếu tin nhắn có chứa các liên kết không cho phép

        # Nếu tin nhắn đến từ nhóm sanbanshopee, chỉ gửi ở phút chẵn
        if group_name == "sanbanshopee" and not is_even_minute():
            print("Tin nhắn từ sanbanshopee không được gửi vì không phải phút chẵn.")
            return  # Dừng xử lý nếu không phải phút chẵn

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
print("Đang lắng nghe tin nhắn từ nhiều nhóm...")
client.start()
client.run_until_disconnected()
