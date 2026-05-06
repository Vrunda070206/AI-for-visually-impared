import base64
import cv2
import numpy as np
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from detection import ObjectDetector
from scene_analysis import SceneAnalyzer
from llm_module import SceneSummarizer
from utils import logger

app = FastAPI(title="AI Blind Assistant API")

# Enable CORS so the Vercel frontend can connect to the local python backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this to your Vercel URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize ML Modules (only loads models once when server starts)
logger.info("Initializing ML Models...")
detector = ObjectDetector()
analyzer = SceneAnalyzer()
summarizer = SceneSummarizer()
logger.info("Backend Server Ready.")

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    logger.info("Client connected via WebSocket")
    
    analysis_counter = 0
    analysis_frequency = 15 # Run heavy LLM reasoning every 15 frames
    
    try:
        while True:
            # Receive base64 image from the frontend
            data = await websocket.receive_text()
            
            if data.startswith("data:image/jpeg;base64,"):
                base64_data = data.split(",")[1]
            elif data.startswith("data:image/png;base64,"):
                base64_data = data.split(",")[1]
            else:
                base64_data = data
                
            img_data = base64.b64decode(base64_data)
            np_arr = np.frombuffer(img_data, np.uint8)
            frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
            
            if frame is None:
                continue
                
            # Run fast object detection
            detections, _ = detector.detect(frame)
            
            response = {"type": "heartbeat", "objects_count": len(detections)}
            
            # Periodically run full scene reasoning
            if analysis_counter % analysis_frequency == 0:
                scene_info = analyzer.analyze(detections)
                summary = summarizer.generate_summary(scene_info)
                
                response = {
                    "type": "analysis",
                    "summary": summary,
                    "counts": scene_info.get("counts", {})
                }
                
            analysis_counter += 1
            
            # Send results back to the frontend
            await websocket.send_json(response)
            
    except WebSocketDisconnect:
        logger.info("Client disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")

@app.get("/")
def read_root():
    return {"message": "AI Blind Assistant Backend is running. Connect via WebSocket at /ws."}
