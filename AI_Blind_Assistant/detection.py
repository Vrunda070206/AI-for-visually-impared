from ultralytics import YOLO
import cv2
from utils import logger

class ObjectDetector:
    """Handles object detection using YOLOv8."""
    
    def __init__(self, model_name='yolov8n.pt'):
        logger.info(f"Loading YOLO model: {model_name}")
        try:
            self.model = YOLO(model_name)
            logger.info("YOLO model loaded successfully.")
        except Exception as e:
            logger.error(f"Failed to load YOLO model: {e}")
            raise e

    def detect(self, frame):
        """
        Runs object detection on a single frame.
        Returns:
            detections (list): List of dictionaries containing 'label', 'confidence', 'bbox'
            annotated_frame (ndarray): Frame with drawn bounding boxes
        """
        results = self.model(frame, verbose=False)
        detections = []
        
        for result in results:
            boxes = result.boxes
            for box in boxes:
                cls_id = int(box.cls[0])
                label = self.model.names[cls_id]
                conf = float(box.conf[0])
                bbox = [int(x) for x in box.xyxy[0].tolist()] # [x1, y1, x2, y2]
                
                detections.append({
                    'label': label,
                    'confidence': conf,
                    'bbox': bbox
                })
                
        # Get the image with bounding boxes drawn
        annotated_frame = results[0].plot()
        return detections, annotated_frame
