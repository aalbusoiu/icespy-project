import json
import base64
import paho.mqtt.client as mqtt

class TTNClient:
    def __init__(self, config_path):
        # Load configuration
        with open(config_path, 'r') as config_file:
            config = json.load(config_file)

        self.APP_ID = config['app_id']
        self.ACCESS_KEY = config['access_key']
        self.REGION = config['region']

        self.BROKER = f"{self.REGION}.cloud.thethings.network"
        self.PORT = 1883
        self.USERNAME = f"{self.APP_ID}@ttn"
        self.PASSWORD = self.ACCESS_KEY
        self.TOPICS = [
            f"v3/{self.APP_ID}@ttn/devices/+/up",
            f"v3/{self.APP_ID}@ttn/devices/+/down/#"
        ]

        # Initialize MQTT client
        self.client = mqtt.Client()
        self.client.username_pw_set(self.USERNAME, self.PASSWORD)
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message

    def on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            print("Connected to TTN MQTT broker")
            for topic in self.TOPICS:
                client.subscribe(topic)
                print(f"Subscribed to {topic}")
        else:
            print(f"Failed to connect, return code {rc}")

    def on_message(self, client, userdata, msg):
        try:
            payload = json.loads(msg.payload.decode())
            if "up" in msg.topic:
                if 'uplink_message' in payload:
                    uplink_message = payload['uplink_message']
                    frm_payload = uplink_message.get('frm_payload')
                    if frm_payload:
                        raw_bytes = base64.b64decode(frm_payload)
                        if len(raw_bytes) == 4:
                            temp_int = int.from_bytes(raw_bytes[0:2], byteorder='big')
                            hum_int = int.from_bytes(raw_bytes[2:4], byteorder='big')
                            temperature = temp_int / 100
                            humidity = hum_int / 100
                            print(f"\nTemperature: {temperature:.2f}°C, Humidity: {humidity:.2f}%")
                            
                            hum_traffic_light = 0
                            
                            if humidity < 50:
                                hum_traffic_light = 3
                            elif humidity < 75:
                                hum_traffic_light = 2
                            else:
                                hum_traffic_light = 1
                                
                            print(f"Traffic light state based on humidity: {hum_traffic_light}")
                            self.send_downlink(device_id="lilygo-ttgo-jan", payload=bytes([hum_traffic_light]))
                        else:
                            print(f"\nUnexpected payload size: {len(raw_bytes)} bytes")
            elif "ack" in msg.topic:
                if 'downlink_ack' in payload:
                    downlink_ack = payload['downlink_ack']
                    frm_payload = downlink_ack.get('frm_payload')
                    if frm_payload:
                        raw_bytes = base64.b64decode(frm_payload)
                        print(f"\nReceived downlink acknowledgment payload: {list(raw_bytes)}")
        except Exception as e:
            print(f"\nError while processing message: {e}")

    def send_downlink(self, device_id, payload):
        downlink_topic = f"v3/{self.APP_ID}@ttn/devices/{device_id}/down/push"
        downlink_payload = {
            "downlinks": [
                {
                    "f_port": 1,
                    "frm_payload": base64.b64encode(payload).decode(),
                    "priority": "NORMAL"
                }
            ]
        }
        result = self.client.publish(downlink_topic, json.dumps(downlink_payload))
        if result.rc == mqtt.MQTT_ERR_SUCCESS:
            print(f"\nDownlink message sent to {device_id}")
        else:
            print(f"\nFailed to send downlink message to {device_id}, error code: {result.rc}")

    def connect(self):
        self.client.connect(self.BROKER, self.PORT, 60)

    def loop_forever(self):
        self.client.loop_forever()
