import os
from telethon.sync import TelegramClient, events
import re
import urllib.parse
import time

# Lấy thông tin từ biến môi trường
api_id = int(os.getenv("API_ID"))  # API_ID từ biến môi trường
api_hash = os.getenv("API_HASH")  # API_HASH từ biến môi trường
source_groups_env = os.getenv("SOURCE_GROUPS")  # Nhóm nguồn từ biến môi trường
destination_group = os.getenv("DESTINATION_GROUP")  # Nhóm đích
affiliate_id = os.getenv("AFFILIATE_ID", "17385530062")  # Affiliate ID từ biến môi trường
new_affiliate_id = "17305270177"  # Affiliate ID mới

# Kiểm tra nếu SOURCE_GROUPS đã được thiết lập
if source_groups_env is None:
    print("Lỗi: SOURCE_GROUPS chưa được thiết lập.")
    exit(1)  # Thoát ứng dụng nếu không có giá trị

# Tách danh sách các nhóm từ biến môi trường, mỗi nhóm cách nhau bằng dấu phẩy
source_groups = source_groups_env.split(",")

# Kết nối với tài khoản Telegram
client = TelegramClient('user', api_id, api_hash)

# Biến đếm số lượng tin nhắn chứa affiliate_id cũ
message_count = 0

def add_https_to_links(text):
    """Thêm https:// trước các liên kết bắt đầu bằng s.shopee.vn"""
    return re.sub(r'\bs\.shopee\.vn', r'https://s.shopee.vn', text)

def convert_to_full_shopee_link(text, affiliate_id):
    """Chuyển đổi link ngắn Shopee thành link đầy đủ với affiliate ID"""
    # Tìm các link Shopee trong tin nhắn
    matches = re.findall(r'https://s\.shopee\.vn/(\S+)', text)
    for match in matches:
        # Mã hóa toàn bộ liên kết đầy đủ, bao gồm cả dấu "/"
        encoded_link = urllib.parse.quote(f"https://s.shopee.vn/{match}", safe="")
        # Tạo link đầy đủ với affiliate ID
        full_link = f"https://shope.ee/an_redir?origin_link={encoded_link}&affiliate_id={affiliate_id}&sub_id=1review"
        # Thay thế link ngắn bằng link đầy đủ
        text = text.replace(f"https://s.shopee.vn/{match}", full_link)
    return text

def is_even_minute():
    """Kiểm tra nếu thời gian hiện tại là phút chẵn"""
    current_minute = time.localtime().tm_min
    return current_minute % 2 == 0

@client.on(events.NewMessage(chats=source_groups))  # Lắng nghe tin nhắn từ nhiều nhóm nguồn
async def forward_message(event):
    global message_count
    try:
        # Lấy nội dung tin nhắn và nhóm gửi tin nhắn
        message = event.message
        group_name = event.chat.title if event.chat else "Unknown"

        # Nếu tin nhắn đến từ nhóm sanbanshopee, chỉ gửi ở phút chẵn
        if group_name == "sanbanshopee" and not is_even_minute():
            print("Tin nhắn từ sanbanshopee không được gửi vì không phải phút chẵn.")
            return  # Dừng xử lý nếu không phải phút chẵn

        # Xử lý nội dung tin nhắn: thêm https:// vào liên kết và chuyển đổi thành link đầy đủ
        if message.text:
            modified_text = add_https_to_links(message.text)  # Thêm https:// vào link
            modified_text = convert_to_full_shopee_link(modified_text, affiliate_id)  # Chuyển đổi link với affiliate ID

            # Đếm số lượng tin nhắn có affiliate_id cũ
            message_count += 1

            if message_count == 100:
                # Sử dụng affiliate_id mới
                modified_text = add_https_to_links(message.text)  # Thêm https:// vào link
                modified_text = convert_to_full_shopee_link(modified_text, new_affiliate_id)  # Chuyển đổi với ID mới

                # Gửi tin nhắn đã chỉnh sửa với affiliate_id mới
                await client.send_message(destination_group, modified_text)
                print(f"Đã chuyển tiếp tin nhắn với affiliate_id mới: {modified_text}")

                # Reset bộ đếm
                message_count = 0
            else:
                # Gửi tin nhắn đã chỉnh sửa với affiliate_id ban đầu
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
