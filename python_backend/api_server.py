"""
FastAPI server for AI Parking Detection System
Provides REST API and WebSocket endpoints for real-time parking data
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
import cv2
import json
import asyncio
import logging
from typing import List, Dict
import numpy as np
from datetime import datetime
import base64
from io import BytesIO

from parking_detector import ParkingDetector

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="AI Parking Detection API",
    description="Real-time parking slot detection using YOLO and OCR",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global detector instance
detector = None
active_connections: List[WebSocket] = []

class ConnectionManager:
    """Manages WebSocket connections for real-time updates"""
    
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"Client connected. Total connections: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        logger.info(f"Client disconnected. Total connections: {len(self.active_connections)}")
    
    async def send_personal_message(self, message: str, websocket: WebSocket):
        try:
            await websocket.send_text(message)
        except Exception as e:
            logger.error(f"Error sending message: {e}")
            self.disconnect(websocket)
    
    async def broadcast(self, message: str):
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception as e:
                logger.error(f"Error broadcasting to connection: {e}")
                disconnected.append(connection)
        
        # Remove disconnected clients
        for conn in disconnected:
            self.disconnect(conn)

manager = ConnectionManager()

@app.on_event("startup")
async def startup_event():
    """Initialize the parking detector on startup"""
    global detector
    try:
        detector = ParkingDetector()
        logger.info("Parking detector initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize parking detector: {e}")

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "AI Parking Detection System API",
        "version": "1.0.0",
        "endpoints": {
            "parking_status": "/api/parking/status",
            "upload_image": "/api/parking/analyze",
            "websocket": "/ws/parking"
        }
    }

@app.get("/api/parking/status")
async def get_parking_status():
    """Get current parking lot status"""
    if not detector:
        return {"error": "Detector not initialized"}
    
    try:
        summary = detector.get_parking_summary()
        return {
            "success": True,
            "data": summary,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting parking status: {e}")
        return {"error": str(e)}

@app.post("/api/parking/analyze")
async def analyze_parking_image(file: UploadFile = File(...)):
    """Analyze uploaded image for parking detection"""
    if not detector:
        return {"error": "Detector not initialized"}
    
    try:
        # Read uploaded image
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if frame is None:
            return {"error": "Invalid image format"}
        
        # Process frame
        processed_frame, summary = detector.process_frame(frame)
        
        # Encode processed frame to base64
        _, buffer = cv2.imencode('.jpg', processed_frame)
        processed_image_b64 = base64.b64encode(buffer).decode('utf-8')
        
        return {
            "success": True,
            "data": {
                "parking_summary": summary,
                "processed_image": f"data:image/jpeg;base64,{processed_image_b64}"
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error analyzing image: {e}")
        return {"error": str(e)}

@app.get("/api/parking/slots")
async def get_parking_slots():
    """Get detailed information about all parking slots"""
    if not detector:
        return {"error": "Detector not initialized"}
    
    try:
        slots_info = []
        for slot in detector.parking_slots.values():
            slots_info.append({
                "id": slot.id,
                "occupied": slot.occupied,
                "confidence": slot.confidence,
                "car_color": slot.car_color,
                "bbox": slot.bbox,
                "last_updated": slot.last_updated
            })
        
        return {
            "success": True,
            "data": {
                "slots": slots_info,
                "total_count": len(slots_info)
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting slots info: {e}")
        return {"error": str(e)}

@app.websocket("/ws/parking")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time parking updates"""
    await manager.connect(websocket)
    
    try:
        while True:
            # Wait for client message (ping/pong or commands)
            try:
                data = await asyncio.wait_for(websocket.receive_text(), timeout=1.0)
                message = json.loads(data)
                
                if message.get("type") == "get_status":
                    # Send current parking status
                    if detector:
                        summary = detector.get_parking_summary()
                        response = {
                            "type": "parking_status",
                            "data": summary,
                            "timestamp": datetime.now().isoformat()
                        }
                        await manager.send_personal_message(json.dumps(response), websocket)
                
            except asyncio.TimeoutError:
                # No message received, continue loop
                pass
            except json.JSONDecodeError:
                logger.warning("Invalid JSON received from client")
            
            # Small delay to prevent excessive CPU usage
            await asyncio.sleep(0.1)
            
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        manager.disconnect(websocket)

@app.get("/api/parking/config")
async def get_detector_config():
    """Get current detector configuration"""
    if not detector:
        return {"error": "Detector not initialized"}
    
    return {
        "success": True,
        "data": {
            "confidence_threshold": detector.confidence_threshold,
            "vehicle_classes": detector.vehicle_classes,
            "total_slots": len(detector.parking_slots),
            "slot_layout": {
                slot_id: slot.bbox for slot_id, slot in detector.parking_slots.items()
            }
        }
    }

@app.post("/api/parking/config")
async def update_detector_config(config: Dict):
    """Update detector configuration"""
    if not detector:
        return {"error": "Detector not initialized"}
    
    try:
        if "confidence_threshold" in config:
            detector.confidence_threshold = float(config["confidence_threshold"])
        
        return {
            "success": True,
            "message": "Configuration updated successfully",
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error updating config: {e}")
        return {"error": str(e)}

# Background task for broadcasting updates (if using video stream)
async def broadcast_parking_updates():
    """Background task to broadcast parking updates to connected clients"""
    while True:
        try:
            if detector and manager.active_connections:
                summary = detector.get_parking_summary()
                message = {
                    "type": "parking_update",
                    "data": summary,
                    "timestamp": datetime.now().isoformat()
                }
                await manager.broadcast(json.dumps(message))
            
            await asyncio.sleep(2)  # Update every 2 seconds
            
        except Exception as e:
            logger.error(f"Error in broadcast task: {e}")
            await asyncio.sleep(5)

# Start background task
@app.on_event("startup")
async def start_background_tasks():
    """Start background tasks"""
    asyncio.create_task(broadcast_parking_updates())

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "api_server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )