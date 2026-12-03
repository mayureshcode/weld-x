import json
import math
import time
import threading

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import rclpy
from rclpy.node import Node
from rclpy.time import Time
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import JointState
from tf2_ros import Buffer, TransformListener

lock = threading.Lock()

state = {
    "last_update": 0,
    "joints": {},
    "tcp": None
}

class Telemetry(Node):
    def __init__(self):
        super().__init__("weldx_preview_telemetry")

        self.sub = self.create_subscription(
            JointState,
            "/joint_states",
            self.update,
            qos_profile_sensor_data
        )

        self.buffer = Buffer()
        self.listener = TransformListener(
            self.buffer, self
        )

        self.create_timer(0.2, self.update_tcp)

    def update(self, msg):
        with lock:
            state["joints"] = {
                name: round(math.degrees(pos), 2)
                for name, pos in zip(
                    msg.name, msg.position
                )
            }
            state["last_update"] = time.monotonic()

    def update_tcp(self):
        try:
            tf = self.buffer.lookup_transform(
                "base_link", "weld_tcp", Time()
            )
            p = tf.transform.translation

            with lock:
                state["tcp"] = {
                    "x": round(p.x, 4),
                    "y": round(p.y, 4),
                    "z": round(p.z, 4)
                }
        except Exception:
            with lock:
                state["tcp"] = None

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/telemetry":
            self.send_error(404)
            return

        with lock:
            live = (
                time.monotonic()
                - state["last_update"] < 2
            )
            data = {
                "live": live,
                "joints": state["joints"] if live else {},
                "tcp": state["tcp"] if live else None,
                "source": "ROS reference robot"
            }

        body = json.dumps(data).encode()

        self.send_response(200)
        self.send_header(
            "Content-Type", "application/json"
        )
        self.send_header(
            "Access-Control-Allow-Origin",
            "http://127.0.0.1:8767"
        )
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass

rclpy.init()
node = Telemetry()

server = ThreadingHTTPServer(
    ("127.0.0.1", 8768), Handler
)

threading.Thread(
    target=server.serve_forever,
    daemon=True
).start()

print("WELD-X telemetry active on port 8768")

try:
    rclpy.spin(node)
except KeyboardInterrupt:
    pass
finally:
    server.shutdown()
    node.destroy_node()
    if rclpy.ok():
        rclpy.shutdown()
