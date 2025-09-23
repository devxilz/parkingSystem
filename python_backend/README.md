# AI-Powered Parking Detection System - Python Backend

This directory contains the Python implementation of the AI-powered parking slot detection system using YOLO for vehicle detection and OCR for slot number recognition.

## Features

- **Real-time Vehicle Detection**: Uses YOLOv8 to detect cars, trucks, motorcycles, and buses
- **Slot Number Recognition**: OCR-based detection of parking slot numbers (A1, A2, B1, etc.)
- **Occupancy Mapping**: Intelligent association of detected vehicles with specific parking slots
- **REST API**: FastAPI-based web service for integration with frontend applications
- **WebSocket Support**: Real-time updates for live monitoring
- **Multi-camera Support**: Handle multiple camera feeds for comprehensive coverage
- **Performance Monitoring**: FPS tracking and system health metrics

## Architecture

```
python_backend/
├── parking_detector.py     # Core YOLO + OCR detection logic
├── api_server.py          # FastAPI web service
├── video_processor.py     # Video stream processing
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## Installation

1. **Install Python Dependencies**:
```bash
pip install -r requirements.txt
```

2. **Download YOLO Model** (automatic on first run):
```python
from ultralytics import YOLO
model = YOLO('yolov8n.pt')  # Downloads automatically
```

## Usage

### 1. Basic Detection (Single Image/Video)

```python
from parking_detector import ParkingDetector
import cv2

# Initialize detector
detector = ParkingDetector()

# Process single frame
frame = cv2.imread('parking_lot.jpg')
processed_frame, summary = detector.process_frame(frame)

# Display results
cv2.imshow('Detection Results', processed_frame)
print(f"Occupied slots: {summary['occupied_slots']}")
```

### 2. Real-time Video Processing

```python
from video_processor import VideoProcessor

# Create processor with webcam
processor = VideoProcessor(source=0)

# Set up callbacks
def on_status_update(status):
    print(f"Parking Status: {status['occupied_slots']}/{status['total_slots']}")

processor.set_status_callback(on_status_update)

# Start processing
processor.start()
```

### 3. Web API Server

```bash
# Start the FastAPI server
python api_server.py

# Or using uvicorn directly
uvicorn api_server:app --host 0.0.0.0 --port 8000 --reload
```

**API Endpoints**:
- `GET /api/parking/status` - Current parking status
- `POST /api/parking/analyze` - Analyze uploaded image
- `GET /api/parking/slots` - Detailed slot information
- `WebSocket /ws/parking` - Real-time updates

### 4. Multi-Camera Setup

```python
from video_processor import MultiCameraProcessor

# Configure multiple cameras
camera_configs = {
    "camera_1": {"source": 0, "zone": "A1-A5"},
    "camera_2": {"source": "rtsp://192.168.1.100/stream", "zone": "B1-B5"},
    "camera_3": {"source": "rtsp://192.168.1.101/stream", "zone": "C1-C5"}
}

# Start multi-camera processing
multi_processor = MultiCameraProcessor(camera_configs)
multi_processor.start_all_cameras()
```

## Detection Process

### 1. Vehicle Detection (YOLO)
- Uses YOLOv8 model trained on COCO dataset
- Detects cars, trucks, buses, motorcycles
- Provides bounding boxes and confidence scores
- Estimates vehicle colors using color analysis

### 2. Slot Number Recognition (OCR)
- Uses EasyOCR to detect text in parking lot
- Validates slot number format (A1, B2, C3, etc.)
- Provides bounding boxes for detected text

### 3. Occupancy Mapping
- Calculates IoU (Intersection over Union) between vehicles and slots
- Associates vehicles with parking slots based on spatial overlap
- Updates occupancy status with confidence scores

## Configuration

### Parking Slot Layout
Modify the `_initialize_parking_slots()` method in `ParkingDetector` to match your parking lot layout:

```python
def _initialize_parking_slots(self):
    slots = {}
    # Define your parking slot coordinates
    # Example: 3 rows (A, B, C) with 5 slots each
    for row_idx, row in enumerate(['A', 'B', 'C']):
        for col in range(1, 6):
            slot_id = f"{row}{col}"
            # Calculate slot position based on your camera view
            x1, y1, x2, y2 = calculate_slot_position(row_idx, col)
            slots[slot_id] = ParkingSlot(id=slot_id, bbox=(x1, y1, x2, y2))
    return slots
```

### Detection Parameters
```python
detector = ParkingDetector(
    model_path="yolov8n.pt",           # YOLO model (n/s/m/l/x)
    confidence_threshold=0.5            # Detection confidence threshold
)
```

## Integration with Frontend

The Python backend provides a REST API that can be consumed by any frontend application:

```javascript
// Get parking status
const response = await fetch('http://localhost:8000/api/parking/status');
const data = await response.json();

// WebSocket for real-time updates
const ws = new WebSocket('ws://localhost:8000/ws/parking');
ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    if (data.type === 'parking_update') {
        updateParkingDisplay(data.data);
    }
};
```

## Performance Optimization

### 1. Model Selection
- **YOLOv8n**: Fastest, lower accuracy (~30 FPS)
- **YOLOv8s**: Balanced speed/accuracy (~25 FPS)
- **YOLOv8m**: Higher accuracy, slower (~20 FPS)

### 2. Processing Optimization
- Frame skipping for real-time processing
- Multi-threading for video capture and processing
- Queue-based frame buffering
- GPU acceleration (CUDA) if available

### 3. Camera Settings
```python
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
cap.set(cv2.CAP_PROP_FPS, 30)
```

## Deployment

### Docker Deployment
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "api_server:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Production Considerations
- Use NGINX as reverse proxy
- Implement proper authentication
- Set up monitoring and logging
- Configure CORS appropriately
- Use Redis for caching and real-time data
- Implement database storage for historical data

## Troubleshooting

### Common Issues

1. **YOLO Model Download Fails**:
```bash
# Manual download
wget https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt
```

2. **Camera Access Issues**:
```python
# Try different camera indices
for i in range(5):
    cap = cv2.VideoCapture(i)
    if cap.isOpened():
        print(f"Camera {i} is available")
```

3. **OCR Accuracy Issues**:
- Ensure good lighting conditions
- Use high-contrast slot number markings
- Adjust OCR confidence threshold
- Consider preprocessing (contrast enhancement, noise reduction)

4. **Performance Issues**:
- Reduce input resolution
- Use lighter YOLO model (yolov8n)
- Implement frame skipping
- Enable GPU acceleration

## License

This project is part of the AI Parking Detection System. See the main project README for license information.