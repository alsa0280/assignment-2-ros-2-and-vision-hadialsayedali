#!/usr/bin/env python

from std_msgs.msg import String
from aisd_msgs.srv import Speak
import rclpy
from rclpy.node import Node

import wave
import struct

import sys
import glob
import os

import whisper

# This node listens for audio paths, then uses a Whisper model to convert the audio into text
class WordsPublisher(Node):
    def __init__(self):
        # Name the node 'words_publisher'
        super().__init__('words_publisher')
        # This node publishes String messages to the 'words' topic
        self.publisher_ = self.create_publisher(String, 'words', 10)
        # This node subscribes to the 'recording' topic and fires its callback each time it receives a message
        self.subscription = self.create_subscription(
            String,
            'recording',
            self.listener_callback,
            10)
        self.subscription

        # Load the base Whisper model
        self.model = whisper.load_model("base")

    # This callback is fired each time the node receives a 'recording' topic message
    # It finds the audio file, then gives it to the Whisper model who converts it to text
    def listener_callback(self, msg):
        # Indicate which audio file is being analyzed
        self.get_logger().info('whisper is analysing: "%s"' % msg.data)
        # Open the audio file
        audio_file = wave.open(msg.data)
        # Note the audio file's frame rate
        fs = audio_file.getframerate()
        # Read all the audio file's frames
        audio_string = audio_file.readframes(-1)
        audio = [struct.unpack("<h", audio_string[i:i+2])[0]
                 for i in range(0, len(audio_string), 2)]

        text = String()
        # Transcribe the audio file, handing over the frame rate and the file path
        text.data = self.mystt(fs, msg.data)
        # Log the transcribed text
        self.get_logger().info('I heard: "%s"' % text.data)
        # Publish the cleaned transcribed text
        self.publisher_.publish(text)

    # This function returns a transcription of an audio file, given its path
    def mystt(self,fs, audio):
        # Call the model, handing the .wav file and receiving a transcription of its contents
        transcription = self.model.transcribe(audio,fp16=False, language='English')
        # Log the raw transcribed result
        self.get_logger().info('transcribe_result is: "%s"' % transcription['text'])
        return transcription['text'].strip()

def main(args=None):
    # Start the ROS2 communication channel for this process
    rclpy.init(args=args)
    # Create the node
    words_publisher = WordsPublisher()
    # Spin the node on the ROS2 communication channel
    rclpy.spin(words_publisher)
    # After the node finishes spinning, release its resources
    words_publisher.destroy_node()
    # Shut down the ROS2 communication channel for this process 
    rclpy.shutdown()
    
if __name__ == "__main__":
    main()
