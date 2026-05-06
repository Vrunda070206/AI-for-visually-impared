import customtkinter as ctk
import cv2
import threading
import time

from detection import ObjectDetector
from scene_analysis import SceneAnalyzer
from llm_module import SceneSummarizer
from speech import SpeechEngine
from ui import BlindAssistantUI
from utils import logger

class App:
    def __init__(self):
        logger.info("Initializing application components...")
        self.root = ctk.CTk()
        self.ui = BlindAssistantUI(self.root, self.start_detection, self.stop_detection)
        
        # Initialize Core Modules
        self.detector = ObjectDetector()
        self.analyzer = SceneAnalyzer()
        self.summarizer = SceneSummarizer()
        self.speech_engine = SpeechEngine()
        
        self.cap = None
        self.is_running = False
        self.camera_thread = None

    def start_detection(self):
        if self.is_running:
            return
            
        logger.info("Attempting to start camera feed...")
        self.cap = cv2.VideoCapture(0) # Change to URL string if using ESP32-CAM
        
        if not self.cap.isOpened():
            logger.error("Failed to open camera.")
            self.ui.update_info("Error: Could not open camera.", {})
            return
            
        self.is_running = True
        self.camera_thread = threading.Thread(target=self.process_frames, daemon=True)
        self.camera_thread.start()
        self.ui.set_voice_status("🎙️ Voice Engine: Active")
        logger.info("Detection started successfully.")

    def stop_detection(self):
        self.is_running = False
        if self.cap:
            self.cap.release()
        try:
            self.ui.video_label.configure(image="", text="Camera stopped.\nPress 'Start Detection' to begin.")
        except Exception:
            pass
        self.ui.set_voice_status("🎙️ Voice Engine: Stopped")
        logger.info("Detection stopped.")

    def process_frames(self):
        # We process every Nth frame for heavy LLM logic, but run YOLO rapidly
        analysis_counter = 0
        analysis_frequency = 10 # Analyze scene every 10 frames to save LLM tokens/compute
        
        while self.is_running and self.cap.isOpened():
            ret, frame = self.cap.read()
            if not ret:
                logger.warning("Failed to read frame from camera.")
                break
                
            # 1. Run Object Detection (fast)
            detections, annotated_frame = self.detector.detect(frame)
            
            # 2. Update Video Feed in UI immediately
            self.root.after(0, self.ui.update_video, annotated_frame)
            
            # 3. Scene Analysis and Summarization (throttled)
            if analysis_counter % analysis_frequency == 0:
                scene_info = self.analyzer.analyze(detections)
                
                # Check if we have any changes worth summarizing (optional optimization here)
                
                summary = self.summarizer.generate_summary(scene_info)
                
                # Speak output
                self.speech_engine.speak(summary)
                
                # Update info text in UI
                self.root.after(0, self.ui.update_info, summary, scene_info.get("counts", {}))
                
            analysis_counter += 1
            
            # Small sleep to yield thread and prevent 100% CPU lock
            time.sleep(0.03)

    def on_closing(self):
        logger.info("Closing application...")
        self.stop_detection()
        self.speech_engine.stop()
        self.root.destroy()

    def run(self):
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.mainloop()

if __name__ == "__main__":
    app = App()
    app.run()
