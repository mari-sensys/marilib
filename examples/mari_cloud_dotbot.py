import time
import sys

from marilib.mari_protocol import MARI_NET_ID_DEFAULT
from marilib.marilib_cloud import MarilibCloud
from marilib.communication_adapter import MQTTAdapter


def on_event(event, event_data):
    """An event handler for the application."""
    pass


def main():
    mari = MarilibCloud(
        on_event,
        mqtt_interface=MQTTAdapter.from_url(sys.argv[1] if len(sys.argv) > 1 else "mqtt://localhost:1883", is_edge=False),
        network_id=int(sys.argv[2], 16) if len(sys.argv) > 2 else MARI_NET_ID_DEFAULT,
    )

    print("Loading connected DotBots...")
    time.sleep(1)
    mari.update()
    print(f"Available DotBots: {mari.nodes_address_str}")

    db_addr = input("Select one to control:")
    mari.update()
    if db_addr not in mari.nodes_address_str:
        print(f"DotBot {db_addr} not found")
    
    print(f"Making DotBot {db_addr} spin")

    # make a square, twice
    for _ in range(0, 2):
        # make a square
        for _ in range(0, 4):
            mari.update()

            # move forward
            mari.send_frame(db_addr, bytes([0x80, 70, 70]))
            time.sleep(0.5)
            # stop
            mari.send_frame(db_addr, bytes([0x80, 0, 0]))
            time.sleep(0.1)

            # turn right
            mari.send_frame(db_addr, bytes([0x80, 70, 0]))
            time.sleep(0.5)
            # stop
            mari.send_frame(db_addr, bytes([0x80, 0, 0]))
            time.sleep(0.1)


if __name__ == "__main__":
    main()
