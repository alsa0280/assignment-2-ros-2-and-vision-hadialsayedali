#!/usr/bin/env python

from std_msgs.msg import String
from aisd_msgs.srv import Speak
import rclpy
from rclpy.node import Node

class SpeakClient(Node):
    def __init__(self):
        super().__init__('speak_client')
        self.cli = self.create_client(Speak, 'speak')
        while not self.cli.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('service not available, waiting again...')
        self.req = Speak.Request()
        self.subscription = self.create_subscription(
            String,
            'words',
            self.listener_callback,
            10)
        self.subscription  # prevent unused variable warning

    def listener_callback(self, msg):
        # Skip empty text, and skip the robot's own voice picked up by the mic
        text = msg.data.strip()
        if not text or text.lower().startswith("i heard"):
            return
        self.get_logger().info('I heard: "%s"' % msg.data)
        # Send the request without blocking; handle the reply when it arrives
        self.req.words = 'I heard: "%s"' % msg.data
        future = self.cli.call_async(self.req)
        future.add_done_callback(self.response_callback)

    def response_callback(self, future):
        # Called by the executor once the speak service replies
        self.get_logger().info('I got: "%s"' % future.result().response)

def main(args=None):

    rclpy.init(args=args)
    speak_client = SpeakClient()
    rclpy.spin(speak_client)
    speak_client.destroy_node()
    rclpy.shutdown()

if __name__ == "__main__":
    main()
