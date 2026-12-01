from machine import Pin, ADC, PWM
import math
import time

NTC_PIN = 26
FAN_PIN = 15
R_FIXED = 10000
R_NTC = 10000
BETA = 3950
T0 = 298.15
TEMP_MIN = 35.0
TEMP_MAX = 60.0
FAN_MIN = 30
FAN_MAX = 100
PWM_FREQ = 100

adc = ADC(Pin(NTC_PIN))
fan = PWM(Pin(FAN_PIN))
fan.freq(PWM_FREQ)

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

print('Fan Controller 130W')
set_fan(100)
time.sleep(2)
current_speed = 100
try:
    while True:
        try:
            temperature = read_temperature()
            target_speed = calculate_speed(temperature)
            if target_speed >= current_speed:
                current_speed = target_speed
            else:
                current_speed = max(target_speed, current_speed - 2)
            set_fan(current_speed)
            if temperature is None:
                print('LOI NTC - FAN 100%')
            else:
                print('TEMP: {:.1f} C | FAN: {:.0f}%'.format(temperature, current_speed))
        except Exception as e:
            current_speed = 100
            set_fan(100)
            print('ERROR:', e)
        time.sleep_ms(500)
finally:
    set_fan(100)
