import network
import time
import urequests
from machine import Pin, ADC, SPI, I2C, PWM
import framebuf
import time
from ssd1306 import SSD1306_SPI
from blynk import Blynk

# Encryption Functions
def encrypt(data, key=0xAA):
    return bytearray([d ^ key for d in data])

def decrypt(data, key=0xAA):
    return bytearray([d ^ key for d in data])

# EEPROM Write with encryption
def write_to_eeprom(i2c, eeprom_addr, data):
    encrypted_data = encrypt(data)
    i2c.writeto(eeprom_addr, encrypted_data)

# EEPROM Read with decryption
def read_from_eeprom(i2c, eeprom_addr, length):
    encrypted_data = i2c.readfrom(eeprom_addr, length)
    return decrypt(encrypted_data)

# SPI OLED Setup
spi = SPI(0, baudrate=1000000, polarity=0, phase=0, sck=Pin(2), mosi=Pin(3))
width = 128
height = 64
dc = Pin(4)
res = Pin(6)
cs = Pin(5)
oled = SSD1306_SPI(width, height, spi, dc, res, cs)

# I2C for EEPROM
i2c = I2C(0, scl=Pin(1), sda=Pin(0), freq=400000)

class OLED_SPI(framebuf.FrameBuffer):
    def __init__(self, width, height, spi, dc, res, cs):
        self.width = width
        self.height = height
        self.spi = spi
        self.dc = dc
        self.res = res
        self.cs = cs
        self.buffer = bytearray(self.height * self.width // 8)
        super().__init__(self.buffer, self.width, self.height, framebuf.MONO_VLSB)
        self.init_display()

    def write_cmd(self, cmd):
        self.dc.value(0)
        self.cs.value(0)
        self.spi.write(bytearray([cmd]))
        self.cs.value(1)

    def write_data(self, buf):
        self.dc.value(1)
        self.cs.value(0)
        self.spi.write(buf)
        self.cs.value(1)

    def init_display(self):
        self.res.value(0)
        time.sleep_ms(20)
        self.res.value(1)
        time.sleep_ms(20)

        for cmd in (0xae, 0x20, 0x00, 0x40, 0xa1, 0xc8, 0xa6, 0xa8, 0x3f, 0xd3, 0x00,
                    0xd5, 0x80, 0xd9, 0xf1, 0xda, 0x12, 0xdb, 0x40, 0x8d, 0x14, 0xaf):
            self.write_cmd(cmd)

    def show(self):
        for page in range(0, self.height // 8):
            self.write_cmd(0xb0 | page)
            self.write_cmd(0x00)
            self.write_cmd(0x10)
            self.write_data(self.buffer[page * self.width:(page + 1) * self.width])

# Initialize OLED
oled = OLED_SPI(width, height, spi, dc, res, cs)
oled.fill(0)
oled.text("System Booting", 5, 20)
oled.show()

# Sensors Setup
pulse_sensor = ADC(Pin(26))  # GP26
mic_sensor = ADC(Pin(27))    # GP27

# Buzzer setup
buzzer = PWM(Pin(18))  # GP18
buzzer.duty_u16(0)

# Blynk Setup
TEMPLATE_ID = "TMPL4-bgPNbdx"
TEMPLATE_NAME = "Heart Monitor"
blynk_token = '-qcAxkNQcdNVbS79XCdZnwGRWFukvmuA'  # Replace with your actual token
blynk_url = "http://blynk.cloud/external/api/update"

# The pin on the Blynk app to update (e.g., virtual pin V1 for heart rate)
BLYNK_VIRTUAL_PIN = 1

# WiFi Setup
def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.connect("iPhone 13", "katsa1312")
    
    while not wlan.isconnected():
        print("Connecting to WiFi...")
        time.sleep(1)
        
    print("Connected to WiFi!")
    print("IP Address:", wlan.ifconfig()[0])
    
# Send data to Blynk
def send_to_blynk(bpm, mic_value):
    try:
        url1 = f"{blynk_url}?token={blynk_token}&V1={bpm}"
        url2 = f"{blynk_url}?token={blynk_token}&V2={mic_value}"
        r1 = urequests.get(url1)
        r1.close()
        r2 = urequests.get(url2)
        r2.close()
        print("Data sent to Blynk!")
    except Exception as e:
        print("Failed to send:", e)

def trigger_blynk_event(event_name, message):
    try:
        url = f"http://blynk.cloud/external/api/logEvent?token={blynk_token}&event={event_name}&description={message}"
        r = urequests.get(url)
        print("Event trigger status code:", r.status_code)
        print("Response:", r.text)
        r.close()
    except Exception as e:
        print("Error triggering Blynk event:", e)
        
# Helper Functions
def read_pulse(duration=5, sample_rate=50):
    import math
    samples = []
    beat_count = 0

    for _ in range(duration * sample_rate):
        value = pulse_sensor.read_u16()
        samples.append(value)
        time.sleep(1 / sample_rate)

    mean = sum(samples) / len(samples)
    stddev = math.sqrt(sum((x - mean) ** 2 for x in samples) / len(samples))
    threshold = mean + 0.5 * stddev

    last_peak_time = 0
    min_spacing = sample_rate * 0.4  # minimum 400 ms between beats

    for i in range(1, len(samples)-1):
        if samples[i-1] < samples[i] > samples[i+1] and samples[i] > threshold:
            if i - last_peak_time > min_spacing:
                beat_count += 1
                last_peak_time = i

    bpm = int((beat_count / duration) * 60)

    print(f"Mean: {mean:.2f}, StdDev: {stddev:.2f}, Threshold: {threshold:.2f}, Beats: {beat_count}, BPM: {bpm}")
    
    return bpm, samples

def read_microphone():
    return mic_sensor.read_u16()

def buzz(level):
    if level == 'normal':
        buzzer.duty_u16(1000)
        buzzer.freq(1000)
    elif level == 'elevated':
        buzzer.duty_u16(3000)
        buzzer.freq(2000)
    elif level == 'critical':
        buzzer.duty_u16(6000)
        buzzer.freq(3000)
    time.sleep(0.5)
    buzzer.duty_u16(0)
    
def map_value(val, in_min, in_max, out_min, out_max):
    return int((val - in_min) * (out_max - out_min) / (in_max - in_min) + out_min)

def update_display(bpm):
    oled.fill(0)
    oled.text("Heart Rate:", 5, 10)
    oled.text(str(bpm) + " BPM", 20, 30)
    if bpm < 60:
        oled.text("Low HR", 20, 50)
    elif bpm <= 100:
        oled.text("Normal", 20, 50)
    else:
        oled.text("High HR!", 20, 50)
    oled.show()
    
def draw_waveform(oled, samples, max_samples=128):
    oled.fill(0)
    oled.text("Pulse Graph", 20, 0)

    # Display only the most recent `max_samples` values
    samples_to_plot = samples[-max_samples:]
    
    min_val = min(samples_to_plot)
    max_val = max(samples_to_plot)

    for x, val in enumerate(samples_to_plot):
        y = map_value(val, min_val, max_val, 63, 16)  # reserve top for text
        oled.pixel(x, y, 1)

    oled.show()

# Main Loop
connect_wifi()  # Connect to WiFi

while True:
    bpm, pulse_wave = read_pulse()
    mic_value = read_microphone()

    print("Pulse:", bpm, "| Mic:", mic_value)

    update_display(bpm)  # Still works as is

    if bpm < 60:
        buzz('elevated')
        trigger_blynk_event("low_hr", f"⚠️ Low Heart Rate: {bpm} BPM")
    
    elif 60 <= bpm <= 100:
        buzz('normal')
        
    else:
        buzz('critical')
        trigger_blynk_event("high_hr", f"⚠️ High Heart Rate: {bpm} BPM")

    send_to_blynk(bpm, mic_value)
    draw_waveform(oled, pulse_wave)
    time.sleep(0.5)