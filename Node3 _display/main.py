import network, time, ujson, urandom
from machine import Pin, SoftI2C
import ssd1306
from umqtt_simple import MQTTClient

print("--- KHOI DONG NODE 3 (OLED DISPLAY) ---")

# --- 1. KHOI TAO MAN HINH OLED ---
# Khai bao giao tiep I2C tai chan 22 (SCL) va 21 (SDA)
i2c = SoftI2C(scl=Pin(22), sda=Pin(21))
oled = ssd1306.SSD1306_I2C(128, 64, i2c)

def update_oled(free_slots, slots):
    oled.fill(0) # Xoa man hinh
    
    # Hien thi tieu de va tong so cho trong
    oled.text("BAI DO XE", 28, 0)
    oled.text("TRONG: {}/6".format(free_slots), 24, 12)
    
    # Chuyen sang bo cuc 2 cot x 3 hang de du cho ghi chu "TRONG" / "CO XE"
    for i in range(3):
        # Cot 1 (O 1, 3, 5) tuong ung voi index 0, 2, 4
        idx1 = i * 2
        stt1 = "TRONG" if slots[idx1] == 1 else "CO XE"
        oled.text("O{}:{}".format(idx1 + 1, stt1), 0, 28 + i*12)
        
        # Cot 2 (O 2, 4, 6) tuong ung voi index 1, 3, 5
        idx2 = i * 2 + 1
        stt2 = "TRONG" if slots[idx2] == 1 else "CO XE"
        oled.text("O{}:{}".format(idx2 + 1, stt2), 64, 28 + i*12)
        
    oled.show()

# Hien thi mac dinh ban dau (Trang thai tat ca deu trong)
update_oled(6, [1, 1, 1, 1, 1, 1])

# --- 2. KET NOI WI-FI ---
sta_if = network.WLAN(network.STA_IF)
sta_if.active(True)
sta_if.connect('Wokwi-GUEST', '')
print("Ket noi WiFi...", end="")
while not sta_if.isconnected():
    time.sleep(0.5)
    print(".", end="")
print("\nWi-Fi OK!")

# --- 3. CAU HINH MQTT ---
MQTT_SERVER = 'broker.emqx.io'
CLIENT_ID = 'node3_oled_' + str(urandom.getrandbits(24))
TOPIC_DATA = b'smart_parking_hcmut_2026_data'
TOPIC_REQ = b'smart_parking_hcmut_2026_req'

# Ham lang nghe va boc tach du lieu tu Node 2
def mqtt_callback(topic, msg):
    try:
        data = ujson.loads(msg.decode('utf-8'))
        f = data.get('f', 0)
        # Lay trang thai chi tiet cua tung o, mac dinh la 1 (trong) neu bi loi
        slots = [
            data.get('s1', 1), data.get('s2', 1), data.get('s3', 1),
            data.get('s4', 1), data.get('s5', 1), data.get('s6', 1)
        ]
        update_oled(f, slots)
        
        # Dinh dang chuoi log theo dung thu tu f, s1 -> s6
        log_str = '{{"f": {}, "s1": {}, "s2": {}, "s3": {}, "s4": {}, "s5": {}, "s6": {}}}'.format(
            f, slots[0], slots[1], slots[2], slots[3], slots[4], slots[5]
        )
        print("-> OLED Updated:", log_str)
    except Exception as e: 
        print("Loi parse JSON:", e)

def connect_mqtt():
    client = MQTTClient(CLIENT_ID, MQTT_SERVER, port=1883, keepalive=30)
    client.set_callback(mqtt_callback)
    client.connect()
    client.subscribe(TOPIC_DATA)
    # Vua khoi dong len la gui lenh "sync" de Node 2 gui lai data lap tuc
    client.publish(TOPIC_REQ, b"sync") 
    print("MQTT Connected!")
    return client

client = None
while client is None:
    try: client = connect_mqtt()
    except: time.sleep(1)

last_ping = time.ticks_ms()

# --- 4. VONG LAP CHINH ---
while True:
    try:
        client.check_msg()
        if time.ticks_diff(time.ticks_ms(), last_ping) > 15000:
            client.ping()
            last_ping = time.ticks_ms()
    except:
        try: client = connect_mqtt()
        except: time.sleep(1)
    time.sleep(0.1)