import network, time, ujson, urandom
from machine import Pin, SoftI2C, PWM
from i2c_lcd import I2cLcd
from umqtt_simple import MQTTClient

print("--- KHOI DONG NODE 1 (GATE) ---")

# --- 1. KHOI TAO PHAN CUNG ---
# Man hinh LCD
i2c = SoftI2C(scl=Pin(22), sda=Pin(21), freq=400000)
lcd = I2cLcd(i2c, 0x27, 2, 16)

# Servo va Nut bam
servo = PWM(Pin(15), freq=50)
btn = Pin(13, Pin.IN, Pin.PULL_UP)

# Den LED & Buzzer (Đã sửa Buzzer sang dạng PWM để phát âm thanh)
led_red = Pin(4, Pin.OUT)
led_green = Pin(5, Pin.OUT)
buzzer = PWM(Pin(18), freq=1000, duty=0)

TOTAL_SLOTS = 6
free_slots = TOTAL_SLOTS

# Ham dieu khien tieng bip (Đã sửa lệnh value thành duty)
def beep(times, duration):
    for _ in range(times):
        buzzer.duty(512)   # Bật còi với mức công suất 50%
        time.sleep(duration)
        buzzer.duty(0)     # Tắt còi
        time.sleep(duration)

# Ham dieu khien goc Servo
def set_servo_angle(angle):
    duty = int(40 + (angle / 180.0) * 75)
    servo.duty(duty)

set_servo_angle(0) # Đóng cổng ban đầu

# --- 2. KET NOI WI-FI ---
sta_if = network.WLAN(network.STA_IF)
sta_if.active(True)
lcd.clear()
lcd.putstr("Ket noi WiFi...")
sta_if.connect('Wokwi-GUEST', '')
while not sta_if.isconnected():
    time.sleep(0.2)
print("Wi-Fi Connected!")

# --- 3. CAU HINH MQTT ---
MQTT_SERVER = 'broker.emqx.io'
CLIENT_ID = 'node1_gate_' + str(urandom.getrandbits(24))
TOPIC_DATA = b'smart_parking_hcmut_2026_data'
TOPIC_REQ = b'smart_parking_hcmut_2026_req'

# Ham cap nhat giao dien LCD va Den giao thong
def update_ui():
    lcd.clear()
    lcd.putstr(f"CHO TRONG: {free_slots}/{TOTAL_SLOTS}\n")
    if free_slots > 0:
        lcd.putstr("XIN MOI VAO!")
        led_green.value(1)  # Con cho -> Den Xanh sang
        led_red.value(0)
    else:
        lcd.putstr("BAI DA DAY!")
        led_green.value(0)
        led_red.value(1)    # Het cho -> Den Do sang

# Ham lang nghe du lieu MQTT
def mqtt_callback(topic, msg):
    global free_slots
    try:
        data = ujson.loads(msg.decode('utf-8'))
        new_free = data.get('f', free_slots)
        if new_free != free_slots:
            free_slots = new_free
            update_ui()
    except Exception as e: pass

def connect_mqtt():
    client = MQTTClient(CLIENT_ID, MQTT_SERVER, port=1883, keepalive=30)
    client.set_callback(mqtt_callback)
    client.connect()
    client.subscribe(TOPIC_DATA)
    client.publish(TOPIC_REQ, b"sync") # Vua bat may la xin Node 2 dong bo ngay
    print("MQTT Connected!")
    return client

client = None
while client is None:
    try: client = connect_mqtt()
    except: time.sleep(1)

update_ui()
last_btn = 1
last_ping = time.ticks_ms()

# --- 4. VONG LAP CHINH ---
while True:
    # 4.1. Duy tri ket noi MQTT
    try:
        client.check_msg()
        if time.ticks_diff(time.ticks_ms(), last_ping) > 15000:
            client.ping()
            last_ping = time.ticks_ms()
    except:
        try: client = connect_mqtt()
        except: time.sleep(1)

    # 4.2. Kiem tra nut bam de mo cong
    curr_btn = btn.value()
    if curr_btn == 0 and last_btn == 1:
        if free_slots > 0:
            # Chap nhan cho vao
            lcd.clear()
            lcd.putstr("XE DANG VAO...\nMO BARRIER!")
            beep(2, 0.15) # Bip 2 tieng ngan
            set_servo_angle(90)
            
            # Cho 5 giay de dong cong nhung van lang nghe MQTT (khong dung man hinh)
            start_wait = time.ticks_ms()
            while time.ticks_diff(time.ticks_ms(), start_wait) < 5000:
                try: client.check_msg()
                except: pass
                time.sleep(0.1)
                
            set_servo_angle(0)
            update_ui()
        else:
            # Tu choi cho vao vi bai day
            lcd.clear()
            lcd.putstr("BAI DA DAY!\nKHONG THE VAO!")
            beep(1, 1.0) # Bip 1 tieng that dai canh bao
            
            # Hien thi thong bao tu choi trong 2 giay
            start_wait = time.ticks_ms()
            while time.ticks_diff(time.ticks_ms(), start_wait) < 2000:
                try: client.check_msg()
                except: pass
                time.sleep(0.1)
                
            update_ui()
            
    last_btn = curr_btn
    time.sleep(0.05)