#!/usr/bin/env python3
"""
Main script to run the AI parking detection system
Supports various modes: webcam, video file, image analysis, or API server
"""

import argparse
import cv2
import sys
import logging
from pathlib import Path

from parking_detector import ParkingDetector
from video_processor import VideoProcessor, MultiCameraProcessor
from api_server import app
import uvicorn

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def run_webcam_detection(camera_index: int = 0):
    """Run detection using webcam"""
    logger.info(f"Starting webcam detection with camera {camera_index}")
    
    processor = VideoProcessor(source=camera_index)
    
    def on_frame_update(frame):
        cv2.imshow('AI Parking Detection - Press Q to quit', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            processor.stop()
    
    def on_status_update(status):
        occupied = status['occupied_slots']
        total = status['total_slots']
        rate = status['occupancy_rate']
        logger.info(f"Parking Status: {occupied}/{total} occupied ({rate:.1f}%)")
    
    processor.set_frame_callback(on_frame_update)
    processor.set_status_callback(on_status_update)
    
    if processor.start():
        try:
            logger.info("Detection started. Press 'Q' in the video window to quit.")
            while processor.running:
                cv2.waitKey(100)
        except KeyboardInterrupt:
            logger.info("Stopping detection...")
        finally:
            processor.stop()
            cv2.destroyAllWindows()
    else:
        logger.error("Failed to start webcam detection")

def run_video_file_detection(video_path: str):
    """Run detection on video file"""
    if not Path(video_path).exists():
        logger.error(f"Video file not found: {video_path}")
        return
    
    logger.info(f"Starting video file detection: {video_path}")
    
    processor = VideoProcessor(source=video_path)
    
    def on_frame_update(frame):
        cv2.imshow('AI Parking Detection - Press Q to quit', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            processor.stop()
    
    def on_status_update(status):
        occupied = status['occupied_slots']
        total = status['total_slots']
        rate = status['occupancy_rate']
        print(f"Frame Status: {occupied}/{total} occupied ({rate:.1f}%)")
    
    processor.set_frame_callback(on_frame_update)
    processor.set_status_callback(on_status_update)
    
    if processor.start():
        try:
            logger.info("Detection started. Press 'Q' in the video window to quit.")
            while processor.running:
                cv2.waitKey(30)  # Slower for video playback
        except KeyboardInterrupt:
            logger.info("Stopping detection...")
        finally:
            processor.stop()
            cv2.destroyAllWindows()
    else:
        logger.error("Failed to start video file detection")

def run_image_analysis(image_path: str, output_path: str = None):
    """Analyze single image"""
    if not Path(image_path).exists():
        logger.error(f"Image file not found: {image_path}")
        return
    
    logger.info(f"Analyzing image: {image_path}")
    
    # Initialize detector
    detector = ParkingDetector()
    
    # Load and process image
    frame = cv2.imread(image_path)
    if frame is None:
        logger.error("Could not load image")
        return
    
    # Process frame
    processed_frame, summary = detector.process_frame(frame)
    
    # Print results
    print("\n" + "="*50)
    print("PARKING DETECTION RESULTS")
    print("="*50)
    print(f"Total Slots: {summary['total_slots']}")
    print(f"Occupied: {summary['occupied_slots']}")
    print(f"Vacant: {summary['vacant_slots']}")
    print(f"Occupancy Rate: {summary['occupancy_rate']:.1f}%")
    print("\nSlot Details:")
    
    for slot_id, details in summary['slot_details'].items():
        status = "OCCUPIED" if details['occupied'] else "VACANT"
        confidence = f" ({details['confidence']:.1f}%)" if details['occupied'] else ""
        color = f" - {details['car_color']}" if details['car_color'] else ""
        print(f"  {slot_id}: {status}{confidence}{color}")
    
    # Save output image
    if output_path:
        cv2.imwrite(output_path, processed_frame)
        logger.info(f"Processed image saved to: {output_path}")
    
    # Display image
    cv2.imshow('Parking Detection Results - Press any key to close', processed_frame)
    cv2.waitKey(0)
    cv2.destroyAllWindows()

def run_api_server(host: str = "0.0.0.0", port: int = 8000):
    """Run the FastAPI server"""
    logger.info(f"Starting API server on {host}:{port}")
    
    try:
        uvicorn.run(
            "api_server:app",
            host=host,
            port=port,
            reload=False,
            log_level="info"
        )
    except Exception as e:
        logger.error(f"Failed to start API server: {e}")

def run_multi_camera(config_file: str):
    """Run multi-camera detection"""
    # This would load camera configuration from a JSON file
    # For demo purposes, using hardcoded config
    
    camera_configs = {
        "camera_1": {"source": 0, "zone": "A1-A5"},
        # Add more cameras as needed
        # "camera_2": {"source": "rtsp://192.168.1.100/stream", "zone": "B1-B5"},
    }
    
    logger.info("Starting multi-camera detection")
    
    processor = MultiCameraProcessor(camera_configs)
    
    try:
        processor.start_all_cameras()
        
        while True:
            # Print combined status every 5 seconds
            import time
            time.sleep(5)
            
            combined_status = processor.get_combined_status()
            logger.info(f"Combined Status: {combined_status['occupied_slots']}/{combined_status['total_slots']} occupied")
            
    except KeyboardInterrupt:
        logger.info("Stopping multi-camera detection...")
    finally:
        processor.stop_all_cameras()

def main():
    """Main function with command line argument parsing"""
    parser = argparse.ArgumentParser(
        description="AI-Powered Parking Detection System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run_detection.py webcam                    # Use default webcam
  python run_detection.py webcam --camera 1         # Use camera index 1
  python run_detection.py video --input video.mp4   # Process video file
  python run_detection.py image --input photo.jpg   # Analyze single image
  python run_detection.py server                    # Start API server
  python run_detection.py multi                     # Multi-camera mode
        """
    )
    
    subparsers = parser.add_subparsers(dest='mode', help='Detection mode')
    
    # Webcam mode
    webcam_parser = subparsers.add_parser('webcam', help='Use webcam for detection')
    webcam_parser.add_argument('--camera', type=int, default=0, help='Camera index (default: 0)')
    
    # Video file mode
    video_parser = subparsers.add_parser('video', help='Process video file')
    video_parser.add_argument('--input', required=True, help='Path to video file')
    
    # Image analysis mode
    image_parser = subparsers.add_parser('image', help='Analyze single image')
    image_parser.add_argument('--input', required=True, help='Path to image file')
    image_parser.add_argument('--output', help='Path to save processed image')
    
    # API server mode
    server_parser = subparsers.add_parser('server', help='Start API server')
    server_parser.add_argument('--host', default='0.0.0.0', help='Server host (default: 0.0.0.0)')
    server_parser.add_argument('--port', type=int, default=8000, help='Server port (default: 8000)')
    
    # Multi-camera mode
    multi_parser = subparsers.add_parser('multi', help='Multi-camera detection')
    multi_parser.add_argument('--config', help='Camera configuration file')
    
    args = parser.parse_args()
    
    if not args.mode:
        parser.print_help()
        return
    
    try:
        if args.mode == 'webcam':
            run_webcam_detection(args.camera)
        elif args.mode == 'video':
            run_video_file_detection(args.input)
        elif args.mode == 'image':
            run_image_analysis(args.input, args.output)
        elif args.mode == 'server':
            run_api_server(args.host, args.port)
        elif args.mode == 'multi':
            run_multi_camera(args.config)
        else:
            logger.error(f"Unknown mode: {args.mode}")
            
    except Exception as e:
        logger.error(f"Error running detection: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()