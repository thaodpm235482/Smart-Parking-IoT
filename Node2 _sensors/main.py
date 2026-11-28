import network, time, urequests, urandom
from machine import Pin
from umqtt_simple import MQTTClient

print("--- KHOI DONG NODE 2 (6 SLOTS) ---")

# --- 1. CAU HINH CAM BIEN ---
sensor_pins = [12, 14, 27, 25, 26, 32]
sensors = [Pin(p, Pin.IN, Pin.PULL_UP) for p in sensor_pins]

# --- 2. KET NOI WI-FI ---
WIFI_SSID = 'Wokwi-GUEST'
WIFI_PASS = ''
sta_if = network.WLAN(network.STA_IF)
sta_if.active(True)
sta_if.connect(WIFI_SSID, WIFI_PASS)
print("Dang cho IP Wi-Fi...", end="")
while not sta_if.isconnected():
    print(".", end="")
    time.sleep(0.5)
print("\nWi-Fi OK!")

# --- 3. CAU HINH MQTT & THINGSPEAK ---
MQTT_SERVER = 'broker.emqx.io'
CLIENT_ID = b'node2_sensor_' + str(urandom.getrandbits(24)).encode()
TOPIC_DATA = b'smart_parking_hcmut_2026_data'
TOPIC_REQ = b'smart_parking_hcmut_2026_req'

THINGSPEAK_API_KEY = 'JXPT76YXOKG6DRZ3'
THINGSPEAK_URL = 'http://api.thingspeak.com/update'

def get_status_payload():
    slots = [s.value() for s in sensors]
    free_count = sum(slots)
    # Dinh dang chuoi JSON theo dung thu tu f, s1 -> s6
    json_str = '{{"f": {}, "s1": {}, "s2": {}, "s3": {}, "s4": {}, "s5": {}, "s6": {}}}'.format(
        free_count, slots[0], slots[1], slots[2], slots[3], slots[4], slots[5]
    )
    return json_str, slots

def publish_data(client):
    json_str, _ = get_status_payload()
    client.publish(TOPIC_DATA, json_str.encode('utf-8'))
    print("Da gui MQTT:", json_str)

def mqtt_callback(topic, msg):
    if topic == TOPIC_REQ:
        publish_data(client)

def connect_mqtt():
    c = MQTTClient(CLIENT_ID, MQTT_SERVER, port=1883, keepalive=30)
    c.set_callback(mqtt_callback)
    c.connect()
    c.subscribe(TOPIC_REQ)
    print("MQTT Connected!")
    return c

client = None
while client is None:
    try: client = connect_mqtt()
    except: time.sleep(1)

publish_data(client)
last_state_str, _ = get_status_payload()
last_ts_time = time.ticks_ms()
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

    curr_state_str, slots = get_status_payload()
    if curr_state_str != last_state_str:
        try:
            client.publish(TOPIC_DATA, curr_state_str.encode('utf-8'))
            print("Cap nhat MQTT:", curr_state_str) # In log ngay khi gat cong tac
            last_state_str = curr_state_str
        except: pass

    # Day du lieu 6 o do len 6 Field cua ThingSpeak moi 16 giay
    if time.ticks_diff(time.ticks_ms(), last_ts_time) > 16000:
        try:
            url = f"{THINGSPEAK_URL}?api_key={THINGSPEAK_API_KEY}&field1={slots[0]}&field2={slots[1]}&field3={slots[2]}&field4={slots[3]}&field5={slots[4]}&field6={slots[5]}"
            res = urequests.get(url)
            res.close()
            print("ThingSpeak Updated 6 Slots!")
            last_ts_time = time.ticks_ms()
        except Exception as e:
            last_ts_time = time.ticks_ms()

    time.sleep(0.1)