# Pico-Fan-130W — V1.1

Điều khiển quạt làm mát bộ sạc 130 W bằng Raspberry Pi Pico, NTC MF52B 10K B3950, quạt 3 dây và còi chủ động 3,3 V.

![Sơ đồ đấu dây](docs/wiring.svg)

## Đấu nối DC cách ly

| Chức năng | GPIO | Chân vật lý |
|---|---|---|
| NTC | GP26 | 31 |
| PWM quạt | GP15 | 20 |
| Còi | GP16 | 21 |
| 3V3 OUT | | 36 |
| AGND | | 33 |
| GND | | 18 |

- 3V3 OUT → R1 10kΩ 1% → GP26 → NTC 10kΩ → AGND. Tụ 100nF từ GP26 xuống AGND.
- GP15 → 100Ω → Gate AO3400A; điện trở 10kΩ từ Gate xuống GND. Source nối GND, Drain nối âm quạt, dương quạt nối nguồn DC đúng định mức. D1 Schottky song song quạt, cathode nối dương, anode nối Drain.
- GP16 → 1kΩ → Base S8050; điện trở 10kΩ từ Base xuống GND. Emitter nối GND, Collector nối âm còi chủ động 3,3 V; dương còi nối nguồn 3,3 V đủ dòng. D2 bảo vệ còi loại điện từ, cathode nối dương. Đối chiếu chân transistor theo datasheet.
- Dây thứ ba quạt để hở và cách điện. Các nguồn DC cách ly dùng chung GND. Không cấp tải trực tiếp từ GPIO.

## Điều khiển

| Nhiệt độ | PWM | Còi |
|---|---|---|
| ≤35°C | 30% | Tắt |
| 35–60°C | Tăng tuyến tính | Tắt |
| 60–70°C | 100% | Tắt nếu chưa kích cảnh báo |
| 70–75°C | 100% | Bíp mỗi 5 giây |
| 75–80°C | 100% | Bíp mỗi giây |
| ≥80°C | 100% | Liên tục |
| Lỗi NTC | 100% | 3 bíp mỗi 4 giây |

Cảnh báo giữ đến khi nhiệt độ xuống dưới 65°C. Khi bật nguồn, còi bíp một tiếng và quạt chạy tối đa 2 giây. Tăng PWM nhanh, giảm từ từ. Còi chạy không chặn vòng điều khiển.

## Cài đặt

Cài MicroPython cho Pico, mở Thonny và lưu main.py lên Pico. Xem nhiệt độ, PWM và trạng thái cảnh báo qua Serial.

## Lưu ý kỹ thuật

PWM 100 Hz và các ngưỡng nhiệt có thể điều chỉnh trong main.py. Không phải mọi quạt 3 dây hỗ trợ PWM qua nguồn; tăng FAN_MIN nếu quạt không quay ổn định. Chưa sử dụng dây TACH để đo RPM hoặc phát hiện kẹt quạt. Còi không thay thế bảo vệ quá nhiệt độc lập. Chỉ đấu nối vùng DC cách ly, không nối phần sơ cấp điện lưới. Ngắt điện trước khi thao tác; gắn NTC bằng vật liệu dẫn nhiệt cách điện tại vùng thứ cấp an toàn.
