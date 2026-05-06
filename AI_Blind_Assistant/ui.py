import customtkinter as ctk
from PIL import Image
import cv2

class BlindAssistantUI:
    """User Interface for the AI Blind Assistant."""
    
    def __init__(self, root, start_cb, stop_cb):
        self.root = root
        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("blue")
        
        self.root.title("AI Blind Assistant System")
        self.root.geometry("1000x650")
        
        # Main Layout
        self.main_frame = ctk.CTkFrame(self.root)
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Left side: Video Feed
        self.video_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.video_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        self.video_label_title = ctk.CTkLabel(self.video_frame, text="Live Environment Feed", font=("Inter", 24, "bold"))
        self.video_label_title.pack(pady=(0, 10))
        
        self.video_label = ctk.CTkLabel(self.video_frame, text="Camera stopped.\nPress 'Start Detection' to begin.", width=640, height=480, fg_color="gray15")
        self.video_label.pack(fill="both", expand=True)
        
        # Right side: Info and Controls
        self.info_frame = ctk.CTkFrame(self.main_frame, width=320)
        self.info_frame.pack(side="right", fill="y", padx=(10, 0))
        self.info_frame.pack_propagate(False) # keep width fixed
        
        # Summary Section
        self.summary_label_title = ctk.CTkLabel(self.info_frame, text="Scene Summary", font=("Inter", 20, "bold"), text_color="#1f6aa5")
        self.summary_label_title.pack(pady=(20, 5), padx=20, anchor="w")
        
        self.summary_text = ctk.CTkLabel(self.info_frame, text="Waiting for analysis...", wraplength=280, font=("Inter", 16), justify="left")
        self.summary_text.pack(pady=(0, 20), padx=20, anchor="w")
        
        # Separator
        self.sep1 = ctk.CTkFrame(self.info_frame, height=2, fg_color="gray30")
        self.sep1.pack(fill="x", padx=20, pady=10)
        
        # Objects Section
        self.objects_label_title = ctk.CTkLabel(self.info_frame, text="Detected Objects", font=("Inter", 20, "bold"), text_color="#1f6aa5")
        self.objects_label_title.pack(pady=(10, 5), padx=20, anchor="w")
        
        self.objects_text = ctk.CTkLabel(self.info_frame, text="None", font=("Inter", 14), justify="left")
        self.objects_text.pack(pady=(0, 20), padx=20, anchor="w")
        
        # Spacer to push controls to bottom
        self.spacer = ctk.CTkFrame(self.info_frame, fg_color="transparent")
        self.spacer.pack(fill="both", expand=True)
        
        # Voice Status
        self.voice_status = ctk.CTkLabel(self.info_frame, text="🎙️ Voice Engine: Ready", font=("Inter", 12), text_color="gray60")
        self.voice_status.pack(pady=(10, 5))
        
        # Controls Section
        self.controls_frame = ctk.CTkFrame(self.info_frame, fg_color="transparent")
        self.controls_frame.pack(fill="x", padx=20, pady=20)
        
        self.start_btn = ctk.CTkButton(self.controls_frame, text="Start Detection", font=("Inter", 14, "bold"), command=start_cb, height=40)
        self.start_btn.pack(fill="x", pady=(0, 10))
        
        self.stop_btn = ctk.CTkButton(self.controls_frame, text="Stop Detection", font=("Inter", 14, "bold"), command=stop_cb, fg_color="#C62828", hover_color="#b71c1c", height=40)
        self.stop_btn.pack(fill="x")

    def update_video(self, frame):
        """Updates the video feed label with the current frame."""
        # Convert BGR (OpenCV) to RGB (Pillow)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(rgb_frame)
        
        # Resize using CTkImage
        ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(640, 480))
        
        self.video_label.configure(image=ctk_img, text="")
        # Keep a reference to prevent garbage collection
        self.video_label._image = ctk_img

    def update_info(self, summary, counts):
        """Updates the text labels with the latest analysis."""
        self.summary_text.configure(text=summary)
        
        if counts:
            objs_str = "\n".join([f"• {v} {k}{'s' if v > 1 else ''}" for k, v in counts.items()])
        else:
            objs_str = "None"
        self.objects_text.configure(text=objs_str)

    def set_voice_status(self, text):
        """Updates the voice engine status indicator."""
        self.voice_status.configure(text=text)
