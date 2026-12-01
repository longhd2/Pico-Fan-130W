# Pico-Fan-130W

Bộ điều khiển quạt làm mát bộ sạc 130 W bằng Raspberry Pi Pico, MicroPython, NTC MF52B 10K B3950 và quạt laptop 3 dây.

## Đấu nối phía điện áp thấp cách ly

- 3V3 OUT (chân 36) -> điện trở 10 kΩ 1% -> GP26/ADC0 (chân 31) -> NTC 10 kΩ -> AGND (chân 33). Tụ 100 nF từ GP26 xuống AGND.
- GP15 (chân 20) -> điện trở 100 Ω -> Gate MOSFET logic-level AO3400A; điện trở 10 kΩ từ Gate xuống GND.
- Source MOSFET -> GND chung; Drain -> dây âm quạt; dây dương quạt -> nguồn DC đúng định mức quạt. Diode Schottky phù hợp mắc song song quạt, cathode về dương, anode về Drain.
- Dây thứ ba để hở, cách điện; kiểm tra sơ đồ chân thực tế, không dựa vào màu dây. Không cấp quạt từ GPIO.

## Cài đặt

Cài MicroPython cho Pico, mở Thonny, lưu `main.py` vào bộ nhớ Pico và khởi động lại. Quạt chạy 100% trong 2 giây; sau đó giảm từ từ. Dưới 35°C PWM 30%, từ 35–60°C tăng tuyến tính, từ 60°C PWM 100%. Lỗi NTC đứt/chập phát hiện được hoặc lỗi đọc trong vòng lặp: PWM 100%.

## Kiểm thử và giới hạn

Chưa kiểm thử trên phần cứng. PWM 100 Hz điều khiển qua nguồn chỉ là cấu hình thử nghiệm, không phải mọi quạt 3 dây đều hỗ trợ. Kiểm tra quạt khởi động và chạy liên tục ở mức PWM thấp; tăng FAN_MIN nếu cần. PWM không đồng nghĩa với RPM; chưa đọc TACH. Nếu quạt không tương thích, dùng điều chỉnh điện áp DC phù hợp. Cảm biến rơi khỏi tản nhiệt, Pico mất nguồn hoặc treo máy không được bảo vệ đầy đủ bằng phần mềm này. Cần bảo vệ quá nhiệt độc lập cho bộ sạc. Chỉ thao tác trên nguồn DC cách ly, ngắt điện và tránh phần sơ cấp điện lưới. Cố định NTC bằng vật liệu dẫn nhiệt cách điện ở vùng thứ cấp an toàn.
