import io
import subprocess
from gtts import gTTS
from pydub import AudioSegment
from aisd_msgs.srv import Speak

import rclpy
from rclpy.node import Node

# This node receives a speak request containing text
# It produces a .wav file containing audio of the text and plays it on the mic
class SpeakService(Node):
    def __init__(self):
        # Call this node 'speak'
        super().__init__('speak')
        # This node is a server for the 'speak' service, and it sends back Speak messages
        # It fires its callback each time it receives a request
        self.srv = self.create_service(Speak, 'speak', self.speak_callback)

    # This callback takes String text, converts it to audio, then plays the audio on speakers
    def speak_callback(self, request, response):
        # Create a temporary file to store the audio
        with io.BytesIO() as f:
            # Send the request text to Google's TTS and write the received MP3 audio to the temporary file
            gTTS(text=request.words, lang='en').write_to_fp(f)
            # Begin reading the audio file from the start
            f.seek(0)
            # Load the audio file into a format that Python can read
            song = AudioSegment.from_file(f, format="mp3")
            # Create a second temporary file to store a WAV version
            wav = io.BytesIO()
            # Export the Pyton-managed audio file into the WAV file (playable by aplay)
            song.export(wav, format="wav")
            # Run the aplay program to play the WAV file through the speakers
            subprocess.run(["aplay", "-q", "-D", "plughw:1,0"], input=wav.getvalue())
        # Return an "OK" status response to the client
        response.response = "OK"
        return response

def main(args=None):
    # Start ROS2 communication for this process
    rclpy.init(args=args)
    # Instantiate the node
    speak_service = SpeakService()
    # Spin the node on the ROS2 communication
    rclpy.spin(speak_service)
    # Free up the node's resources
    speak_service.destroy_node()
    # Shut down the ROS2 communication process
    rclpy.shutdown()

if __name__=="__main__":
    main()
