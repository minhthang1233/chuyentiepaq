import os
import asyncio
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

# Kết nối với tài khoản Telegram
client = TelegramClient('user', api_id, api_hash)

def add_https_to_links(text):
    """Thêm https:// trước các liên kết bắt đầu bằng s.shopee.vn"""
    return re.sub(r'\bs\.shopee\.vn', r'https://s.shopee.vn', text)

def convert_to_full_shopee_link(text, affiliate_id):
    """Chuyển đổi link ngắn Shopee thành link đầy đủ với affiliate ID"""
    matches = re.findall(r'https://s\.shopee\.vn/(\S+)', text)
    for match in matches:
        # Mã hóa toàn bộ URL
        encoded_link = urllib.parse.quote(f"https://s.shopee.vn/{match}", safe="")
        full_link = f"https://shope.ee/an_redir?origin_link={encoded_link}&affiliate_id={affiliate_id}&sub_id=1review"
        text = text.replace(f"https://s.shopee.vn/{match}", full_link)
    return text

async def on_message(event):
    """Xử lý tin nhắn nhận được từ nhóm và chuyển tiếp vào nhóm đích"""
    try:
        message = event.message
        if message.text:
            modified_text = add_https_to_links(message.text)  # Thêm https vào link
            modified_text = convert_to_full_shopee_link(modified_text, affiliate_id)  # Chuyển đổi link thành đầy đủ
        else:
            modified_text = message.text

        # Gửi tin nhắn đã chỉnh sửa vào nhóm đích
        await client.send_message(destination_group, modified_text)
        print(f"Đã chuyển tiếp tin nhắn: {modified_text}")
    except Exception as e:
        print(f"Lỗi khi chuyển tiếp tin nhắn: {e}")

async def forward_message_from_group(group, is_timed):
    """Chuyển tiếp tin nhắn từ nhóm vào nhóm đích theo thời gian định kỳ hoặc ngay lập tức"""
    # Lắng nghe tin nhắn từ nhóm và xử lý
    client.add_event_handler(on_message, events.NewMessage(chats=group))

    # Nếu nhóm cần gửi tin nhắn theo thời gian, thiết lập lịch gửi
    if is_timed:
        while True:
            current_time = time.localtime()
            # Gửi tin nhắn vào các phút lẻ (1, 3, 5, 7,...)
            if current_time.tm_min % 2 != 0:  # Chỉ gửi ở phút lẻ
                await client.send_message(destination_group, f"Tin nhắn từ nhóm {group} theo lịch.")
            await asyncio.sleep(60)  # Chờ 1 phút trước khi kiểm tra lại
    else:
        await asyncio.sleep(1)  # Nếu không cần gửi theo thời gian thì chỉ lắng nghe tin nhắn

# Bắt đầu lắng nghe và gửi tin nhắn theo lịch
async def main():
    print("Đang lắng nghe tin nhắn...")
    
    # Kết nối client
    await client.connect()  # Đảm bảo kết nối đã thành công
    
    if not client.is_connected():
        print("Không thể kết nối đến Telegram.")
        return
    
    # Gửi tin nhắn từ các nhóm A, B, C vào các phút lẻ
    tasks = []
    for group in source_groups_a_b_c:
        tasks.append(asyncio.create_task(forward_message_from_group(group, True)))  # Gửi tin nhắn theo thời gian

    # Gửi tất cả tin nhắn từ nhóm C, D, E ngay lập tức
    for group in source_groups_c_d_e:
        tasks.append(asyncio.create_task(forward_message_from_group(group, False)))  # Gửi tin nhắn ngay lập tức

    # Chạy tất cả các task
    await asyncio.gather(*tasks)

# Bắt đầu ứng dụng
asyncio.run(main())
