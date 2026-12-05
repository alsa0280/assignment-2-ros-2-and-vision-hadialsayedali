import io
import subprocess
from gtts import gTTS
from pydub import AudioSegment
from aisd_msgs.srv import Speak

import rclpy
from rclpy.node import Node

class SpeakService(Node):
    def __init__(self):
        super().__init__('speak')
        self.srv = self.create_service(Speak, 'speak', self.speak_callback)

    def speak_callback(self, request, response):
        with io.BytesIO() as f:
            gTTS(text=request.words, lang='en').write_to_fp(f)
            f.seek(0)
            song = AudioSegment.from_file(f, format="mp3")
            wav = io.BytesIO()
            song.export(wav, format="wav")
            subprocess.run(["aplay", "-q", "-D", "plughw:1,0"], input=wav.getvalue())
        response.response = "OK"
        return response

def main(args=None):
    rclpy.init(args=args)
    speak_service = SpeakService()
    rclpy.spin(speak_service)
    speak_service.destroy_node()
    rclpy.shutdown()

if __name__=="__main__":
    main()
