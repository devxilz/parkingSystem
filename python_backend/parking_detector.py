"""
AI-Powered Parking Slot Detection System using YOLO and OCR
This module handles real-time parking slot occupancy detection
"""

import cv2
import numpy as np
from ultralytics import YOLO
import easyocr
import json
import time
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class ParkingSlot:
    """Data class for parking slot information"""
    id: str
    bbox: Tuple[int, int, int, int]  # x1, y1, x2, y2
    occupied: bool = False
    confidence: float = 0.0
    car_color: Optional[str] = None
    last_updated: float = 0.0

@dataclass
class DetectedCar:
    """Data class for detected car information"""
    bbox: Tuple[int, int, int, int]
    confidence: float
    class_id: int
    color: Optional[str] = None

class ParkingDetector:
    """Main class for parking slot detection using YOLO and OCR"""
    
    def __init__(self, model_path: str = "yolov8n.pt", confidence_threshold: float = 0.5):
        """
        Initialize the parking detector
        
        Args:
            model_path: Path to YOLO model file
            confidence_threshold: Minimum confidence for detections
        """
        self.model = YOLO(model_path)
        self.ocr_reader = easyocr.Reader(['en'])
        self.confidence_threshold = confidence_threshold
        
        # Define parking slot positions (would be calibrated for each camera)
        self.parking_slots = self._initialize_parking_slots()
        
        # Car class ID in COCO dataset (cars, trucks, buses, motorcycles)
        self.vehicle_classes = [2, 3, 5, 7]  # car, motorcycle, bus, truck
        
        logger.info("Parking detector initialized successfully")
    
    def _initialize_parking_slots(self) -> Dict[str, ParkingSlot]:
        """Initialize parking slot positions - would be calibrated per camera"""
        slots = {}
        
        # Example coordinates for a 3x5 parking lot (would be calibrated)
        slot_width, slot_height = 120, 200
        start_x, start_y = 100, 150
        spacing_x, spacing_y = 140, 220
        
        rows = ['A', 'B', 'C']
        for row_idx, row in enumerate(rows):
            for col in range(1, 6):  # 1-5
                slot_id = f"{row}{col}"
                x1 = start_x + (col - 1) * spacing_x
                y1 = start_y + row_idx * spacing_y
                x2 = x1 + slot_width
                y2 = y1 + slot_height
                
                slots[slot_id] = ParkingSlot(
                    id=slot_id,
                    bbox=(x1, y1, x2, y2)
                )
        
        return slots
    
    def detect_vehicles(self, frame: np.ndarray) -> List[DetectedCar]:
        """
        Detect vehicles in the frame using YOLO
        
        Args:
            frame: Input video frame
            
        Returns:
            List of detected cars with bounding boxes and confidence
        """
        results = self.model(frame, verbose=False)
        detected_cars = []
        
        for result in results:
            boxes = result.boxes
            if boxes is not None:
                for box in boxes:
                    class_id = int(box.cls[0])
                    confidence = float(box.conf[0])
                    
                    # Only process vehicle classes with sufficient confidence
                    if class_id in self.vehicle_classes and confidence >= self.confidence_threshold:
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy().astype(int)
                        
                        # Estimate car color (simplified)
                        car_color = self._estimate_car_color(frame, (x1, y1, x2, y2))
                        
                        detected_cars.append(DetectedCar(
                            bbox=(x1, y1, x2, y2),
                            confidence=confidence,
                            class_id=class_id,
                            color=car_color
                        ))
        
        return detected_cars
    
    def detect_slot_numbers(self, frame: np.ndarray) -> Dict[str, Tuple[int, int, int, int]]:
        """
        Detect parking slot numbers using OCR
        
        Args:
            frame: Input video frame
            
        Returns:
            Dictionary mapping slot IDs to their bounding boxes
        """
        detected_slots = {}
        
        # Use OCR to find text in the image
        results = self.ocr_reader.readtext(frame)
        
        for (bbox, text, confidence) in results:
            if confidence > 0.5:  # OCR confidence threshold
                # Clean and validate slot number format (A1, B2, etc.)
                text = text.strip().upper()
                if self._is_valid_slot_id(text):
                    # Convert bbox to integer coordinates
                    x_coords = [point[0] for point in bbox]
                    y_coords = [point[1] for point in bbox]
                    x1, y1 = int(min(x_coords)), int(min(y_coords))
                    x2, y2 = int(max(x_coords)), int(max(y_coords))
                    
                    detected_slots[text] = (x1, y1, x2, y2)
        
        return detected_slots
    
    def _is_valid_slot_id(self, text: str) -> bool:
        """Check if text matches parking slot ID pattern"""
        if len(text) != 2:
            return False
        return text[0] in 'ABC' and text[1] in '12345'
    
    def _estimate_car_color(self, frame: np.ndarray, bbox: Tuple[int, int, int, int]) -> str:
        """
        Estimate the dominant color of a detected car
        
        Args:
            frame: Input frame
            bbox: Car bounding box (x1, y1, x2, y2)
            
        Returns:
            Estimated color name
        """
        x1, y1, x2, y2 = bbox
        car_region = frame[y1:y2, x1:x2]
        
        if car_region.size == 0:
            return "unknown"
        
        # Calculate mean color
        mean_color = np.mean(car_region.reshape(-1, 3), axis=0)
        
        # Simple color classification
        b, g, r = mean_color
        
        if r > g and r > b:
            return "red"
        elif g > r and g > b:
            return "green"
        elif b > r and b > g:
            return "blue"
        elif r > 150 and g > 150 and b > 150:
            return "white"
        elif r < 80 and g < 80 and b < 80:
            return "black"
        else:
            return "gray"
    
    def calculate_overlap(self, bbox1: Tuple[int, int, int, int], 
                         bbox2: Tuple[int, int, int, int]) -> float:
        """Calculate IoU (Intersection over Union) between two bounding boxes"""
        x1_1, y1_1, x2_1, y2_1 = bbox1
        x1_2, y1_2, x2_2, y2_2 = bbox2
        
        # Calculate intersection
        x1_i = max(x1_1, x1_2)
        y1_i = max(y1_1, y1_2)
        x2_i = min(x2_1, x2_2)
        y2_i = min(y2_1, y2_2)
        
        if x2_i <= x1_i or y2_i <= y1_i:
            return 0.0
        
        intersection = (x2_i - x1_i) * (y2_i - y1_i)
        area1 = (x2_1 - x1_1) * (y2_1 - y1_1)
        area2 = (x2_2 - x1_2) * (y2_2 - y1_2)
        union = area1 + area2 - intersection
        
        return intersection / union if union > 0 else 0.0
    
    def update_parking_status(self, detected_cars: List[DetectedCar]) -> Dict[str, ParkingSlot]:
        """
        Update parking slot occupancy based on detected cars
        
        Args:
            detected_cars: List of detected vehicles
            
        Returns:
            Updated parking slots with occupancy status
        """
        current_time = time.time()
        
        # Reset all slots to vacant
        for slot in self.parking_slots.values():
            slot.occupied = False
            slot.confidence = 0.0
            slot.car_color = None
        
        # Check each detected car against parking slots
        for car in detected_cars:
            best_slot = None
            best_overlap = 0.0
            
            for slot in self.parking_slots.values():
                overlap = self.calculate_overlap(car.bbox, slot.bbox)
                if overlap > best_overlap and overlap > 0.3:  # Minimum overlap threshold
                    best_overlap = overlap
                    best_slot = slot
            
            if best_slot:
                best_slot.occupied = True
                best_slot.confidence = car.confidence * 100
                best_slot.car_color = car.color
                best_slot.last_updated = current_time
        
        return self.parking_slots
    
    def draw_detections(self, frame: np.ndarray, detected_cars: List[DetectedCar], 
                       detected_slots: Dict[str, Tuple[int, int, int, int]]) -> np.ndarray:
        """
        Draw detection results on the frame
        
        Args:
            frame: Input frame
            detected_cars: List of detected cars
            detected_slots: Dictionary of detected slot numbers
            
        Returns:
            Frame with drawn detections
        """
        output_frame = frame.copy()
        
        # Draw car detections (green boxes)
        for car in detected_cars:
            x1, y1, x2, y2 = car.bbox
            cv2.rectangle(output_frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(output_frame, f'CAR {car.confidence:.1f}%', 
                       (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        
        # Draw slot number detections (orange boxes)
        for slot_id, bbox in detected_slots.items():
            x1, y1, x2, y2 = bbox
            cv2.rectangle(output_frame, (x1, y1), (x2, y2), (0, 165, 255), 2)
            cv2.putText(output_frame, f'SLOT {slot_id}', 
                       (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 165, 255), 2)
        
        # Draw parking slot status
        for slot in self.parking_slots.values():
            x1, y1, x2, y2 = slot.bbox
            color = (0, 0, 255) if slot.occupied else (0, 255, 0)  # Red if occupied, green if vacant
            status = "OCCUPIED" if slot.occupied else "VACANT"
            
            # Draw slot boundary
            cv2.rectangle(output_frame, (x1, y1), (x2, y2), color, 2)
            
            # Draw status text
            cv2.putText(output_frame, f'{slot.id}: {status}', 
                       (x1, y2 + 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
            
            if slot.occupied and slot.confidence > 0:
                cv2.putText(output_frame, f'{slot.confidence:.1f}%', 
                           (x1, y2 + 35), cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)
        
        return output_frame
    
    def get_parking_summary(self) -> Dict:
        """Get current parking lot summary"""
        total_slots = len(self.parking_slots)
        occupied_slots = sum(1 for slot in self.parking_slots.values() if slot.occupied)
        vacant_slots = total_slots - occupied_slots
        
        slot_status = {}
        for slot in self.parking_slots.values():
            slot_status[slot.id] = {
                'occupied': slot.occupied,
                'confidence': slot.confidence,
                'car_color': slot.car_color,
                'last_updated': slot.last_updated
            }
        
        return {
            'total_slots': total_slots,
            'occupied_slots': occupied_slots,
            'vacant_slots': vacant_slots,
            'occupancy_rate': (occupied_slots / total_slots) * 100,
            'slot_details': slot_status,
            'timestamp': time.time()
        }
    
    def process_frame(self, frame: np.ndarray) -> Tuple[np.ndarray, Dict]:
        """
        Process a single frame for parking detection
        
        Args:
            frame: Input video frame
            
        Returns:
            Tuple of (processed_frame, parking_summary)
        """
        # Detect vehicles and slot numbers
        detected_cars = self.detect_vehicles(frame)
        detected_slots = self.detect_slot_numbers(frame)
        
        # Update parking status
        self.update_parking_status(detected_cars)
        
        # Draw detections on frame
        output_frame = self.draw_detections(frame, detected_cars, detected_slots)
        
        # Get summary
        summary = self.get_parking_summary()
        
        return output_frame, summary

def main():
    """Main function for testing the parking detector"""
    # Initialize detector
    detector = ParkingDetector()
    
    # Initialize video capture (0 for webcam, or path to video file)
    cap = cv2.VideoCapture(0)  # Change to video file path if needed
    
    if not cap.isOpened():
        logger.error("Could not open video source")
        return
    
    logger.info("Starting parking detection system...")
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                logger.warning("Could not read frame")
                break
            
            # Process frame
            processed_frame, summary = detector.process_frame(frame)
            
            # Display results
            cv2.imshow('AI Parking Detection System', processed_frame)
            
            # Print summary every 30 frames
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
                
    except KeyboardInterrupt:
        logger.info("Detection stopped by user")
    
    finally:
        cap.release()
        cv2.destroyAllWindows()
        logger.info("Parking detection system stopped")

if __name__ == "__main__":
    main()