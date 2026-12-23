import random
import os
from datetime import datetime, timedelta
from faker import Faker

# Khởi tạo Faker tiếng Việt
fake = Faker('vi_VN')
random.seed(42)

# Thư mục lưu các file CSV xuất ra
OUTPUT_DIR = "data_csv"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def write_csv(filename, headers, rows):
    path = os.path.join(OUTPUT_DIR, filename)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(",".join(headers) + "\n")
        for r in rows:
            # Xử lý dấu phẩy/nháy kép trong chuỗi nếu có
            line = ",".join([f'"{str(x).replace(chr(34), chr(34)*2)}"' if ',' in str(x) else str(x) for x in r])
            f.write(line + "\n")
    print(f"-> Đã tạo xong {filename}: {len(rows)} dòng")

# 1. hotels (5 khách sạn)
hotels = []
hotel_names = [
    "Khách sạn Grand Hà Nội", "Khách sạn Sài Gòn Pearl",
    "Khách sạn Đà Nẵng Ocean", "Khách sạn Nha Trang Bay",
    "Khách sạn Phú Quốc Resort"
]
for i, name in enumerate(hotel_names, 1):
    hotels.append([
        i, name, fake.address().replace("\n", ", "),
        f"0243{random.randint(100000,999999)}", f"contact{i}@hoteldt07.vn",
        "Khách sạn tiêu chuẩn cao cấp", "ACTIVE", "2026-01-01 08:00:00"
    ])
write_csv("hotels.csv", ["hotel_id","hotel_name","address","phone","email","description","hotel_status","created_at"], hotels)

# 2. room_types (20 loại phòng)
room_types = []
rt_templates = [("Standard", 2, 500000), ("Deluxe", 2, 900000), ("Family", 4, 1500000), ("Suite", 2, 2500000)]
rt_id = 1
for h_id in range(1, 6):
    for t_name, cap, price in rt_templates:
        room_types.append([rt_id, h_id, t_name, f"Phòng {t_name} tiện nghi", cap, price, "2026-01-01 08:00:00"])
        rt_id += 1
write_csv("room_types.csv", ["room_type_id","hotel_id","type_name","description","capacity","base_price","created_at"], room_types)

# 3. rooms (100 phòng)
rooms = []
r_id = 1
for rt in room_types:
    for floor in range(1, 6):
        rooms.append([r_id, rt[0], f"{floor}{rt[0]:02d}", floor, "ACTIVE", "Phòng sạch đẹp"])
        r_id += 1
write_csv("rooms.csv", ["room_id","room_type_id","room_number","floor","room_status","note"], rooms)

# 4. customers (2.000 khách hàng)
customers = []
used_cccd = set()
for c_id in range(1, 2001):
    while True:
        cccd = f"0{random.randint(10,99)}{random.randint(100000000,999999999)}"
        if cccd not in used_cccd:
            used_cccd.add(cccd)
            break
    customers.append([
        c_id, fake.name(), f"09{random.randint(10000000,99999999)}",
        f"khach{c_id}@gmail.com", fake.address().replace("\n", ", "),
        cccd, "2026-01-01 09:00:00"
    ])
write_csv("customers.csv", ["customer_id","full_name","phone","email","address","identity_number","created_at"], customers)

# 5. employees (30 nhân viên)
employees = []
positions = ["ADMIN", "MANAGER", "RECEPTIONIST"]
for e_id in range(1, 31):
    employees.append([
        e_id, random.randint(1, 5), fake.name(), f"09{random.randint(10000000,99999999)}",
        f"nv{e_id}@hoteldt07.vn", random.choice(positions), "2025-06-01", "ACTIVE"
    ])
write_csv("employees.csv", ["employee_id","hotel_id","full_name","phone","email","position","hire_date","employee_status"], employees)

# 6. reservations (10.000 bản ghi đặt phòng chính)
reservations = []
statuses = ["PENDING", "CONFIRMED", "CHECKED_IN", "COMPLETED", "CANCELLED", "NO_SHOW"]
b_types = ["INDIVIDUAL", "GROUP"]
start_base = datetime(2025, 1, 1)

for res_id in range(1, 10001):
    c_id = random.randint(1, 2000)
    e_id = random.randint(1, 30)
    res_code = f"RES{res_id:06d}"
    b_type = random.choice(b_types)
    checkin = start_base + timedelta(days=random.randint(0, 700))
    checkout = checkin + timedelta(days=random.randint(1, 5))
    b_date = checkin - timedelta(days=random.randint(1, 30))
    status = random.choice(statuses)
    reservations.append([
        res_id, c_id, e_id, res_code, b_type,
        b_date.strftime("%Y-%m-%d %H:%M:%S"),
        checkin.strftime("%Y-%m-%d"), checkout.strftime("%Y-%m-%d"),
        status, "", ""
    ])
write_csv("reservations.csv", ["reservation_id","customer_id","employee_id","reservation_code","booking_type","booking_date","expected_checkin","expected_checkout","reservation_status","special_request","note"], reservations)

# 7. reservation_rooms (10.000 bản ghi chi tiết phòng)
res_rooms = []
for rr_id, res in enumerate(reservations, 1):
    rt = random.choice(room_types)
    r_id = random.randint(1, 100)
    res_rooms.append([
        rr_id, res[0], rt[0], r_id, random.randint(1, rt[4]),
        rt[5], res[6], res[7], "ACTIVE"
    ])
write_csv("reservation_rooms.csv", ["reservation_room_id","reservation_id","room_type_id","room_id","guest_count","nightly_price","checkin_date","checkout_date","room_booking_status"], res_rooms)

# 8. reservation_status_history (100.000 bản ghi -> Đạt chuẩn >= 100.000 dòng!)
history = []
h_id = 1
for res in reservations:
    res_id = res[0]
    b_time = datetime.strptime(res[5], "%Y-%m-%d %H:%M:%S")
    # Mỗi đơn đặt phòng sinh 10 bản ghi lịch sử chuyển trạng thái -> tổng 100.000 dòng
    prev_st = "PENDING"
    for step in range(10):
        new_st = random.choice(statuses)
        t = b_time + timedelta(hours=step * 2)
        history.append([h_id, res_id, prev_st, new_st, random.randint(1, 30), t.strftime("%Y-%m-%d %H:%M:%S"), "Cap nhat tu dong"])
        prev_st = new_st
        h_id += 1
write_csv("reservation_status_history.csv", ["history_id","reservation_id","old_status","new_status","changed_by","changed_at","reason"], history)

print("\n=== HOÀN TẤT SINH DỮ LIỆU! Mở thư mục 'data_csv' để xem các file ===")