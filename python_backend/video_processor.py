"""
Video processing module for real-time parking detection
Handles video streams from cameras and processes frames continuously
"""

import cv2
import numpy as np
import threading
import queue
import time
import json
import logging
from typing import Optional, Callable, Dict
from datetime import datetime

from parking_detector import ParkingDetector

logger = logging.getLogger(__name__)

class VideoProcessor:
    """Handles video stream processing for parking detection"""
    
    def __init__(self, source: str = 0, detector: Optional[ParkingDetector] = None):
        """
        Initialize video processor
        
        Args:
            source: Video source (camera index, file path, or RTSP URL)
            detector: ParkingDetector instance
        """
        self.source = source
        self.detector = detector or ParkingDetector()
        self.cap = None
        self.frame_queue = queue.Queue(maxsize=10)
        self.result_queue = queue.Queue(maxsize=10)
        self.running = False
        self.threads = []
        
        # Performance metrics
        self.fps_counter = 0
        self.fps_start_time = time.time()
        self.current_fps = 0.0
        
        # Callbacks for real-time updates
        self.status_callback: Optional[Callable] = None
        self.frame_callback: Optional[Callable] = None
    
    def set_status_callback(self, callback: Callable[[Dict], None]):
        """Set callback function for parking status updates"""
        self.status_callback = callback
    
    def set_frame_callback(self, callback: Callable[[np.ndarray], None]):
        """Set callback function for processed frame updates"""
        self.frame_callback = callback
    
    def start(self) -> bool:
        """Start video processing"""
        try:
            # Initialize video capture
            self.cap = cv2.VideoCapture(self.source)
            if not self.cap.isOpened():
                logger.error(f"Could not open video source: {self.source}")
                return False
            
            # Set camera properties for better performance
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
            self.cap.set(cv2.CAP_PROP_FPS, 30)
            
            self.running = True
            
            # Start processing threads
            self.threads = [
                threading.Thread(target=self._capture_frames, daemon=True),
                threading.Thread(target=self._process_frames, daemon=True),
                threading.Thread(target=self._handle_results, daemon=True)
            ]
            
            for thread in self.threads:
                thread.start()
            
            logger.info(f"Video processor started with source: {self.source}")
            return True
            
        except Exception as e:
            logger.error(f"Error starting video processor: {e}")
            return False
    
    def stop(self):
        """Stop video processing"""
        self.running = False
        
        # Wait for threads to finish
        for thread in self.threads:
            if thread.is_alive():
                thread.join(timeout=2.0)
        
        # Release video capture
        if self.cap:
            self.cap.release()
        
        logger.info("Video processor stopped")
    
    def _capture_frames(self):
        """Thread function to capture frames from video source"""
        while self.running:
            try:
                ret, frame = self.cap.read()
                if not ret:
                    logger.warning("Could not read frame from video source")
                    time.sleep(0.1)
                    continue
                
                # Add frame to queue (drop oldest if queue is full)
                if not self.frame_queue.full():
                    self.frame_queue.put(frame)
                else:
                    # Drop oldest frame and add new one
                    try:
                        self.frame_queue.get_nowait()
                        self.frame_queue.put(frame)
                    except queue.Empty:
                        pass
                
                # Small delay to control frame rate
                time.sleep(1/30)  # ~30 FPS
                
            except Exception as e:
                logger.error(f"Error capturing frame: {e}")
                time.sleep(0.1)
    
    def _process_frames(self):
        """Thread function to process frames for parking detection"""
        while self.running:
            try:
                # Get frame from queue
                frame = self.frame_queue.get(timeout=1.0)
                
                # Process frame with detector
                processed_frame, summary = self.detector.process_frame(frame)
                
                # Add timestamp to summary
                summary['processing_timestamp'] = datetime.now().isoformat()
                summary['fps'] = self.current_fps
                
                # Add result to queue
                if not self.result_queue.full():
                    self.result_queue.put((processed_frame, summary))
                else:
                    # Drop oldest result
                    try:
                        self.result_queue.get_nowait()
                        self.result_queue.put((processed_frame, summary))
                    except queue.Empty:
                        pass
                
                # Update FPS counter
                self._update_fps()
                
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"Error processing frame: {e}")
                time.sleep(0.1)
    
    def _handle_results(self):
        """Thread function to handle processed results"""
        while self.running:
            try:
                # Get result from queue
                processed_frame, summary = self.result_queue.get(timeout=1.0)
                
                # Call callbacks if set
                if self.status_callback:
                    self.status_callback(summary)
                
                if self.frame_callback:
                    self.frame_callback(processed_frame)
                
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"Error handling result: {e}")
                time.sleep(0.1)
    
    def _update_fps(self):
        """Update FPS calculation"""
        self.fps_counter += 1
        current_time = time.time()
        
        if current_time - self.fps_start_time >= 1.0:  # Update every second
            self.current_fps = self.fps_counter / (current_time - self.fps_start_time)
            self.fps_counter = 0
            self.fps_start_time = current_time
    
    def get_current_status(self) -> Optional[Dict]:
        """Get the most recent parking status"""
        try:
            if not self.result_queue.empty():
                _, summary = self.result_queue.queue[-1]  # Get most recent
                return summary
        except Exception as e:
            logger.error(f"Error getting current status: {e}")
        
        return None
    
    def save_snapshot(self, filename: str) -> bool:
        """Save current frame as snapshot"""
        try:
            if not self.result_queue.empty():
                processed_frame, _ = self.result_queue.queue[-1]
                cv2.imwrite(filename, processed_frame)
                logger.info(f"Snapshot saved: {filename}")
                return True
        except Exception as e:
            logger.error(f"Error saving snapshot: {e}")
        
        return False

class MultiCameraProcessor:
    """Handles multiple camera feeds for comprehensive parking lot coverage"""
    
    def __init__(self, camera_configs: Dict[str, Dict]):
        """
        Initialize multi-camera processor
        
        Args:
            camera_configs: Dictionary of camera configurations
                {
                    "camera_1": {"source": 0, "zone": "A1-A5"},
                    "camera_2": {"source": "rtsp://...", "zone": "B1-B5"}
                }
        """
        self.camera_configs = camera_configs
        self.processors = {}
        self.combined_status = {}
        self.running = False
    
    def start_all_cameras(self):
        """Start processing for all cameras"""
        self.running = True
        
        for camera_id, config in self.camera_configs.items():
            try:
                # Create detector for this camera zone
                detector = ParkingDetector()
                
                # Create processor
                processor = VideoProcessor(
                    source=config["source"],
                    detector=detector
                )
                
                # Set callback to update combined status
                processor.set_status_callback(
                    lambda status, cam_id=camera_id: self._update_combined_status(cam_id, status)
                )
                
                # Start processor
                if processor.start():
                    self.processors[camera_id] = processor
                    logger.info(f"Started camera {camera_id} for zone {config.get('zone', 'unknown')}")
                else:
                    logger.error(f"Failed to start camera {camera_id}")
                    
            except Exception as e:
                logger.error(f"Error starting camera {camera_id}: {e}")
    
    def stop_all_cameras(self):
        """Stop all camera processors"""
        self.running = False
        
        for camera_id, processor in self.processors.items():
            try:
                processor.stop()
                logger.info(f"Stopped camera {camera_id}")
            except Exception as e:
                logger.error(f"Error stopping camera {camera_id}: {e}")
        
        self.processors.clear()
    
    def _update_combined_status(self, camera_id: str, status: Dict):
        """Update combined status from individual camera"""
        self.combined_status[camera_id] = {
            'status': status,
            'last_update': datetime.now().isoformat(),
            'zone': self.camera_configs[camera_id].get('zone', 'unknown')
        }
    
    def get_combined_status(self) -> Dict:
        """Get combined status from all cameras"""
        total_slots = 0
        total_occupied = 0
        
        for camera_data in self.combined_status.values():
            status = camera_data['status']
            total_slots += status.get('total_slots', 0)
            total_occupied += status.get('occupied_slots', 0)
        
        return {
            'total_slots': total_slots,
            'occupied_slots': total_occupied,
            'vacant_slots': total_slots - total_occupied,
            'occupancy_rate': (total_occupied / total_slots * 100) if total_slots > 0 else 0,
            'cameras': self.combined_status,
            'timestamp': datetime.now().isoformat()
        }

def main():
    """Main function for testing video processor"""
    # Create video processor
    processor = VideoProcessor(source=0)  # Use webcam
    
    # Set up callbacks
    def on_status_update(status):
        print(f"Parking Status: {status['occupied_slots']}/{status['total_slots']} occupied")
    
    def on_frame_update(frame):
        cv2.imshow('Parking Detection', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            processor.stop()
    
    processor.set_status_callback(on_status_update)
    processor.set_frame_callback(on_frame_update)
    
    # Start processing
    if processor.start():
        try:
            # Keep running until stopped
            while processor.running:
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("Stopping video processor...")
        finally:
            processor.stop()
            cv2.destroyAllWindows()
    else:
        logger.error("Failed to start video processor")

if __name__ == "__main__":
    main()