import os
from telethon.sync import TelegramClient, events
import re
import urllib.parse
import time

# Lấy thông tin từ biến môi trường
api_id = int(os.getenv("API_ID"))  # API_ID từ biến môi trường
api_hash = os.getenv("API_HASH")  # API_HASH từ biến môi trường
source_groups_a_b_c = os.getenv("SOURCE_GROUPS_A_B_C").split(",")  # Các nhóm A, B, C
source_groups_c_d_e = os.getenv("SOURCE_GROUPS_C_D_E").split(",")  # Các nhóm C, D, E
destination_group = os.getenv("DESTINATION_GROUP")  # Nhóm đích
affiliate_id = os.getenv("AFFILIATE_ID", "17385530062")  # Affiliate ID từ biến môi trường
new_affiliate_id = "17305270177"  # Affiliate ID mới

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

async def forward_message(event, group_name, is_timed):
    global message_count
    try:
        message = event.message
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

        # Gửi tin nhắn vào phút chẵn nếu nhóm là A, B, C
        if group_name in source_groups_a_b_c:
            current_time = time.localtime()
            if current_time.tm_min % 2 == 0:  # Kiểm tra nếu phút là số chẵn
                await client.send_message(destination_group, modified_text)
                print(f"Đã gửi tin nhắn vào phút chẵn: {modified_text}")
        # Gửi tin nhắn ngay lập tức nếu nhóm là C, D, E
        elif group_name in source_groups_c_d_e:
            await client.send_message(destination_group, modified_text)
            print(f"Đã gửi tin nhắn ngay lập tức: {modified_text}")

    except Exception as e:
        print(f"Lỗi khi chuyển tiếp tin nhắn: {e}")

# Bắt đầu lắng nghe tin nhắn từ các nhóm
@client.on(events.NewMessage(chats=source_groups_a_b_c + source_groups_c_d_e))
async def handler(event):
    group_name = event.chat.title if event.chat else "Unknown group"
    # Kiểm tra nếu nhóm cần gửi tin nhắn vào các phút chẵn hoặc ngay lập tức
    if group_name in source_groups_a_b_c:
        await forward_message(event, group_name, is_timed=True)  # Gửi tin nhắn vào phút chẵn
    elif group_name in source_groups_c_d_e:
        await forward_message(event, group_name, is_timed=False)  # Gửi tin nhắn ngay lập tức

# Bắt đầu lắng nghe và kết nối
print("Đang lắng nghe tin nhắn...")
client.start()
client.run_until_disconnected()
