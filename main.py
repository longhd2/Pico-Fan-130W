from machine import Pin, ADC, PWM
import math
import time

VERSION = "1.1"
NTC_PIN = 26
FAN_PIN = 15
BUZZER_PIN = 16  # Active buzzer via NPN, active HIGH
R_FIXED = 10000
R_NTC = 10000
BETA = 3950
T0 = 298.15
TEMP_MIN = 35.0
TEMP_MAX = 60.0
FAN_MIN = 30
FAN_MAX = 100
PWM_FREQ = 100

ALARM_ON = 70.0
ALARM_FAST = 75.0
ALARM_CRITICAL = 80.0
ALARM_CLEAR = 65.0
SAMPLE_MS = 500

adc = ADC(Pin(NTC_PIN))
fan = PWM(Pin(FAN_PIN))
fan.freq(PWM_FREQ)
buzzer = Pin(BUZZER_PIN, Pin.OUT, value=0)

def set_fan(speed):
    speed = max(0, min(100, speed))
    fan.duty_u16(int(speed * 65535 / 100))

def read_temperature():
    total = 0
    for _ in range(32):
        total += adc.read_u16()
        time.sleep_ms(2)
    raw = total / 32
    if raw <= 100 or raw >= 65435:
        return None
    resistance = R_FIXED * raw / (65535 - raw)
    return 1.0 / (1.0 / T0 + math.log(resistance / R_NTC) / BETA) - 273.15

def calculate_speed(temp):
    if temp is None or temp >= TEMP_MAX:
        return FAN_MAX
    if temp <= TEMP_MIN:
        return FAN_MIN
    return FAN_MIN + (temp - TEMP_MIN) / (TEMP_MAX - TEMP_MIN) * (FAN_MAX - FAN_MIN)

def alarm_mode(temp, latched):
    if temp is None:
        return "NTC_ERROR", True
    if temp >= ALARM_ON:
        latched = True
    elif temp < ALARM_CLEAR:
        latched = False
    if not latched:
        return "OFF", False
    if temp >= ALARM_CRITICAL:
        return "CRITICAL", True
    if temp >= ALARM_FAST:
        return "FAST", True
    return "WARN", True

def update_buzzer(mode, elapsed):
    if mode == "CRITICAL":
        on = True
    elif mode == "FAST":
        on = elapsed % 1000 < 200
    elif mode == "WARN":
        on = elapsed % 5000 < 200
    elif mode == "NTC_ERROR":
        phase = elapsed % 4000
        on = phase < 900 and phase % 300 < 150
    else:
        on = False
    buzzer.value(int(on))

print("Pico-Fan-130W v" + VERSION)
set_fan(100)
buzzer.on()
time.sleep_ms(150)
buzzer.off()
time.sleep_ms(1850)

current_speed = 100
latched = False
mode = "OFF"
mode_start = time.ticks_ms()
next_sample = time.ticks_ms()

try:
    while True:
        now = time.ticks_ms()
        if time.ticks_diff(now, next_sample) >= 0:
            next_sample = time.ticks_add(now, SAMPLE_MS)
            try:
                temperature = read_temperature()
            except Exception as exc:
                temperature = None
                print("ADC ERROR:", exc)

            target_speed = calculate_speed(temperature)
            if target_speed >= current_speed:
                current_speed = target_speed
            else:
                current_speed = max(target_speed, current_speed - 2)
            set_fan(current_speed)

            new_mode, latched = alarm_mode(temperature, latched)
            if new_mode != mode:
                mode = new_mode
                mode_start = time.ticks_ms()

            if temperature is None:
                print("LOI NTC | FAN 100% | ALARM:", mode)
            else:
                print("TEMP: {:.1f} C | FAN: {:.0f}% | ALARM: {}".format(
                    temperature, current_speed, mode))

        update_buzzer(mode, time.ticks_diff(time.ticks_ms(), mode_start))
        time.sleep_ms(20)
finally:
    set_fan(100)
    buzzer.on()
