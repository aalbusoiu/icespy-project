import threading
from mqtt_client import TTNClient

def main():
    ttn_client = TTNClient('config.json')
    ttn_client.connect()

    # Run MQTT client in a separate thread
    mqtt_thread = threading.Thread(target=ttn_client.loop_forever)
    mqtt_thread.daemon = True
    mqtt_thread.start()

    while True:
        command = input("Enter a command (send downlink / exit): ").strip()

        if "send downlink" in command:
            device_id = input("Enter device ID: ").strip()
            payload_data = input("Enter traffic light state (1 = r, 2 = y, 3 = g, 4 = ry, 5 = yg, 6 = rg, 7 = all, other = off): ").strip()
            try:
                payload = bytes([int(x) for x in payload_data.split(",")])
                ttn_client.send_downlink(device_id, payload)
            except ValueError:
                print("Invalid payload format. Please enter valid byte values.")
        elif command == "exit":
            print("Exiting program...")
            break
        else:
            print("Unknown command. Try again.")

if __name__ == "__main__":
    main()
