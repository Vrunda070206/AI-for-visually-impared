import pyttsx3
import threading
import queue
import time
from utils import logger

class SpeechEngine:
    """Handles Text-to-Speech synthesis in a background thread."""
    
    def __init__(self, cooldown_seconds=10):
        self.cooldown_seconds = cooldown_seconds
        self.last_spoken_text = ""
        self.last_spoken_time = 0
        
        self.speech_queue = queue.Queue()
        self.is_running = True
        
        # Start the worker thread
        self.worker_thread = threading.Thread(target=self._speech_worker, daemon=True)
        self.worker_thread.start()
        logger.info("Speech engine initialized.")

    def _speech_worker(self):
        """Background thread that processes the speech queue."""
        # Initialize pyttsx3 in the same thread where it will run
        try:
            engine = pyttsx3.init()
            # Set properties (optional)
            rate = engine.getProperty('rate')
            engine.setProperty('rate', rate - 20) # Slightly slower for clarity
        except Exception as e:
            logger.error(f"Failed to initialize pyttsx3: {e}")
            return

        while self.is_running:
            try:
                text = self.speech_queue.get(timeout=1)
                
                logger.info(f"Speaking: '{text}'")
                engine.say(text)
                engine.runAndWait()
                
                self.speech_queue.task_done()
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"Error during speech synthesis: {e}")

    def speak(self, text):
        """
        Requests to speak the text.
        Includes a smart update system to prevent spamming.
        """
        current_time = time.time()
        
        # Cooldown logic
        is_same_text = (text == self.last_spoken_text)
        time_since_last = current_time - self.last_spoken_time
        
        if is_same_text and time_since_last < self.cooldown_seconds:
            # Skip speaking if it's the exact same message and within cooldown
            return
            
        if not is_same_text and time_since_last < 2.0:
            # Avoid speaking completely new things too rapidly back-to-back (2 sec absolute minimum)
            return

        self.last_spoken_text = text
        self.last_spoken_time = current_time
        
        # Clear queue to ensure we only say the latest relevant thing, dropping old stale messages
        with self.speech_queue.mutex:
            self.speech_queue.queue.clear()
            
        self.speech_queue.put(text)

    def stop(self):
        """Stops the speech engine thread."""
        self.is_running = False
        self.worker_thread.join(timeout=2)
