import time
import sys

from marilib.mari_protocol import MARI_NET_ID_DEFAULT
from marilib.marilib_cloud import MarilibCloud
from marilib.communication_adapter import MQTTAdapter
from marilib.model import EdgeEvent


def on_event(event, event_data):
    """An event handler for the application."""
    if event == EdgeEvent.GATEWAY_INFO:
        return
    print(".", end="", flush=True)


def main():
    mari_cloud = MarilibCloud(
        on_event,
        mqtt_interface=MQTTAdapter.from_url(sys.argv[1] if len(sys.argv) > 1 else "mqtt://localhost:1883", is_edge=False),
        network_id=int(sys.argv[2], 16) if len(sys.argv) > 2 else MARI_NET_ID_DEFAULT,
    )

    while True:
        mari_cloud.update()
        for node in mari_cloud.nodes:
            # print(f"Sending frame to {node.address:016X}")
            mari_cloud.send_frame(dst=node.address, payload=b"NORMAL_APP_DATA")
            print(",", end="", flush=True)
        statistics = [
            (f"{node.address:016X}", node.stats.received_rssi_dbm()) for node in mari_cloud.nodes
        ]
        print(f"Network statistics: {statistics}")
        time.sleep(1)


if __name__ == "__main__":
    main()
