#!/usr/bin/env python

from std_msgs.msg import String
from aisd_msgs.srv import Speak
import rclpy
from rclpy.node import Node

# This node takes a transcribed phrase and submits a request to the speaking service
class SpeakClient(Node):
    def __init__(self):
        # Name this node 'speak_client'
        super().__init__('speak_client')
        # Register this node as a client to the 'speak' service, sending Speak messages
        self.cli = self.create_client(Speak, 'speak')
        # If the node is still waiting for the 'speak' service's server, note this and wait 1 second
        while not self.cli.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('service not available, waiting again...')
        # Create an empty Request object, preparing to send a Speak message
        self.req = Speak.Request()
        # This node subscribes to the 'words' topic, from which it receives Strings
        # Each time it receives a message, it fires its callback function
        self.subscription = self.create_subscription(
            String,
            'words',
            self.listener_callback,
            10)
        self.subscription

    # This function is fired each time the node receives a message
    # It takes the String transcription, logs it, and makes a request to the speaking service
    def listener_callback(self, msg):
        # Skip empty text, and skip (what is likely) the robot's own voice picked up by the mic
        text = msg.data.strip()
        if not text or text.lower().startswith("i heard"):
            return
        self.get_logger().info('I heard: "%s"' % msg.data)
        # Send the request without blocking
        # Handle the reply when it arrives, without blocking the logic
        self.req.words = 'I heard: "%s"' % msg.data
        future = self.cli.call_async(self.req)
        # When the server response is received, fire a callback to log the result status
        future.add_done_callback(self.response_callback)

    # This function fires when the speaker service responds, logging its status (e.g., OK)
    def response_callback(self, future):
        self.get_logger().info('I got: "%s"' % future.result().response)

def main(args=None):
    # Start ros2 communication process
    rclpy.init(args=args)
    # Instantiate node
    speak_client = SpeakClient()
    # Spin the node on communication process
    rclpy.spin(speak_client)
    # Free up node's resources
    speak_client.destroy_node()
    # Shut down this ros2 communication process
    rclpy.shutdown()

if __name__ == "__main__":
    main()
