import pyttsx3
import threading
import queue

class AudioManager:
    def __init__(self):
        self.engine = None
        self.queue = queue.Queue()
        self.is_running = False
        self.enabled = False
        
    def start(self):
        """Starts the audio thread."""
        if self.is_running:
            return
            
        self.is_running = True
        self.thread = threading.Thread(target=self._run_loop, daemon=True)
        self.thread.start()
        
    def _run_loop(self):
        """Internal loop to process TTS requests."""
        try:
            self.engine = pyttsx3.init()
            # Try to set a good voice
            voices = self.engine.getProperty('voices')
            for voice in voices:
                if "spanish" in voice.name.lower() or "es" in voice.languages:
                    self.engine.setProperty('voice', voice.id)
                    break
                    
            self.engine.setProperty('rate', 150) # Slower for dramatic effect
            
            while self.is_running:
                try:
                    text = self.queue.get(timeout=1)
                    if text and self.enabled:
                        self.engine.say(text)
                        self.engine.runAndWait()
                    self.queue.task_done()
                except queue.Empty:
                    continue
                except Exception as e:
                    print(f"Audio Error: {e}")
                    
        except Exception as e:
            print(f"Failed to init TTS: {e}")

    def speak(self, text: str):
        """Queues text to be spoken."""
        if self.enabled:
            self.queue.put(text)

    def stop(self):
        self.is_running = False
        if self.thread:
            self.thread.join(timeout=1)

    def toggle(self) -> bool:
        self.enabled = not self.enabled
        return self.enabled

# Global instance
audio = AudioManager()
