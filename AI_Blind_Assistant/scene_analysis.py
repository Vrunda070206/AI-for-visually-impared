class SceneAnalyzer:
    """Converts raw YOLO object detections into structured scene information."""
    
    def __init__(self):
        pass
        
    def analyze(self, detections):
        """
        Takes a list of detection dictionaries and returns structured scene info.
        """
        labels = [d['label'] for d in detections]
        counts = {}
        for label in labels:
            counts[label] = counts.get(label, 0) + 1
            
        activities = []
        
        # Rule-based simple reasoning
        if counts.get('person', 0) >= 2 and counts.get('table', 0) >= 1:
            activities.append("gathering around table")
        elif counts.get('person', 0) == 1 and counts.get('laptop', 0) >= 1:
            activities.append("working on laptop")
        elif counts.get('person', 0) >= 1 and counts.get('door', 0) >= 1:
            activities.append("near door")
            
        scene_info = {
            "counts": counts,
            "activities": activities,
            "raw_labels": labels
        }
        return scene_info
