#!/usr/bin/env python3
"""
Modular Camera Service for Access Control Integration
This module provides a clean interface for camera operations that can be
easily integrated into larger systems like access control.
"""
import os
import logging
import threading
import time
from typing import Dict, List, Optional, Callable
from datetime import datetime

# Set GPIO environment variables for compatibility
os.environ['GPIO_ENABLED'] = 'true'
os.environ['GPIO_CAMERA_1_PIN'] = '18'
os.environ['GPIO_CAMERA_2_PIN'] = '19'

from capture_service import CameraService
from uploader import ImageUploader
from local_storage import LocalStorageManager
from gpio_service import gpio_service
import config

class CameraServiceManager:
    """
    Main camera service manager that can be integrated into access control systems.
    Provides a clean API for camera operations, image management, and GPIO triggers.
    """
    
    def __init__(self, max_images: int = 50, storage_dir: str = "images"):
        """
        Initialize the camera service manager.
        
        Args:
            max_images: Maximum number of images to store locally
            storage_dir: Directory to store images
        """
        self.logger = logging.getLogger(__name__)
        self.max_images = max_images
        self.storage_dir = storage_dir
        
        # Initialize services
        self.camera_service = None
        self.uploader = None
        self.storage_manager = None
        self.gpio_status = {'camera_1': False, 'camera_2': False}
        
        # Callbacks for external systems
        self.capture_callbacks: List[Callable] = []
        self.upload_callbacks: List[Callable] = []
        self.gpio_callbacks: List[Callable] = []
        
        # System status
        self.system_status = {
            'online': True,
            'last_check': datetime.now(),
            'successful_uploads': 0,
            'failed_uploads': 0,
            'pending_uploads': 0,
            'total_captures': 0
        }
        
        # Initialize services
        self._initialize_services()
    
    def _initialize_services(self):
        """Initialize all camera services."""
        try:
            self.camera_service = CameraService()
            self.uploader = ImageUploader()
            self.storage_manager = LocalStorageManager(max_images=self.max_images)
            
            # Initialize GPIO service
            if gpio_service.is_gpio_available():
                gpio_service.register_callback('camera_1', self._gpio_camera_1_callback)
                gpio_service.register_callback('camera_2', self._gpio_camera_2_callback)
                gpio_service.start_monitoring()
                self.logger.info("GPIO service initialized and monitoring started")
            else:
                self.logger.info("GPIO service not available or disabled")
            
            # Start background upload thread
            self._start_upload_thread()
            
            self.logger.info("Camera service manager initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize camera services: {e}")
            raise
    
    def _gpio_camera_1_callback(self):
        """GPIO callback for camera 1 trigger."""
        self._handle_gpio_trigger('camera_1')
    
    def _gpio_camera_2_callback(self):
        """GPIO callback for camera 2 trigger."""
        self._handle_gpio_trigger('camera_2')
    
    def _handle_gpio_trigger(self, camera_id: str):
        """Handle GPIO trigger for a camera."""
        try:
            # Capture image
            location = self.capture_image(camera_id)
            
            # Notify external systems
            for callback in self.gpio_callbacks:
                try:
                    callback(camera_id, location, 'gpio_trigger')
                except Exception as e:
                    self.logger.error(f"Error in GPIO callback: {e}")
            
            self.logger.info(f"GPIO trigger handled for {camera_id}: {location}")
            
        except Exception as e:
            self.logger.error(f"Error handling GPIO trigger for {camera_id}: {e}")
    
    def _start_upload_thread(self):
        """Start background upload thread."""
        def upload_worker():
            while True:
                try:
                    if self.storage_manager and self.uploader:
                        # Check internet connection
                        if self._check_internet_connection():
                            # Upload queued images
                            upload_queue = self.storage_manager.get_upload_queue()
                            for img_info in upload_queue[:5]:  # Upload up to 5 at a time
                                try:
                                    location = self.uploader.upload(img_info['filepath'])
                                    if location:
                                        self.storage_manager.mark_as_uploaded(img_info['filename'])
                                        self.system_status['successful_uploads'] += 1
                                        
                                        # Notify external systems
                                        for callback in self.upload_callbacks:
                                            try:
                                                callback(img_info['filename'], location, 'success')
                                            except Exception as e:
                                                self.logger.error(f"Error in upload callback: {e}")
                                        
                                        self.logger.info(f"Successfully uploaded: {img_info['filename']}")
                                    else:
                                        self.system_status['failed_uploads'] += 1
                                        break
                                except Exception as e:
                                    self.logger.error(f"Upload error: {e}")
                                    self.system_status['failed_uploads'] += 1
                                    break
                    
                    time.sleep(10)  # Check every 10 seconds
                    
                except Exception as e:
                    self.logger.error(f"Error in upload worker: {e}")
                    time.sleep(30)  # Wait longer on error
        
        upload_thread = threading.Thread(target=upload_worker, daemon=True)
        upload_thread.start()
        self.logger.info("Background upload thread started")
    
    def _check_internet_connection(self) -> bool:
        """Check if internet connection is available."""
        try:
            import requests
            response = requests.get('https://www.google.com', timeout=5)
            return response.status_code == 200
        except:
            return False
    
    # Public API Methods
    
    def capture_image(self, camera_id: str) -> Optional[str]:
        """
        Capture an image from the specified camera.
        
        Args:
            camera_id: Camera identifier ('camera_1' or 'camera_2')
            
        Returns:
            Local file path if successful, None if failed
        """
        try:
            if camera_id == 'camera_1':
                location = self.camera_service.capture_camera_1()
            elif camera_id == 'camera_2':
                location = self.camera_service.capture_camera_2()
            else:
                raise ValueError(f"Invalid camera ID: {camera_id}")
            
            if location and location.startswith('local:'):
                filepath = location[6:]  # Remove 'local:' prefix
                self.storage_manager.add_image(filepath)
                self.system_status['total_captures'] += 1
                
                # Notify external systems
                for callback in self.capture_callbacks:
                    try:
                        callback(camera_id, filepath, 'manual_capture')
                    except Exception as e:
                        self.logger.error(f"Error in capture callback: {e}")
                
                return filepath
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error capturing image from {camera_id}: {e}")
            return None
    
    def get_images(self) -> List[Dict]:
        """Get list of all stored images."""
        if self.storage_manager:
            return self.storage_manager.get_images()
        return []
    
    def get_upload_queue(self) -> List[Dict]:
        """Get list of images pending upload."""
        if self.storage_manager:
            return self.storage_manager.get_upload_queue()
        return []
    
    def get_system_status(self) -> Dict:
        """Get current system status."""
        status = self.system_status.copy()
        
        if self.storage_manager:
            status['local_images'] = self.storage_manager.get_image_count()
            status['pending_uploads'] = len(self.storage_manager.get_upload_queue())
            status['successful_uploads'] = self.storage_manager.get_uploaded_count()
        
        status['gpio_available'] = gpio_service.is_gpio_available()
        status['gpio_status'] = self.gpio_status.copy()
        status['online'] = self._check_internet_connection()
        status['last_check'] = datetime.now()
        
        return status
    
    def toggle_gpio(self, camera_id: str, enabled: bool) -> bool:
        """
        Toggle GPIO monitoring for a camera.
        
        Args:
            camera_id: Camera identifier ('camera_1' or 'camera_2')
            enabled: Whether to enable GPIO monitoring
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if camera_id not in ['camera_1', 'camera_2']:
                return False
            
            if not gpio_service.is_gpio_available():
                return False
            
            self.gpio_status[camera_id] = enabled
            self.logger.info(f"GPIO monitoring {'enabled' if enabled else 'disabled'} for {camera_id}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error toggling GPIO for {camera_id}: {e}")
            return False
    
    def force_upload(self) -> Dict:
        """
        Force upload of all queued images.
        
        Returns:
            Dictionary with upload results
        """
        results = {'uploaded': 0, 'failed': 0, 'errors': []}
        
        try:
            if not self.storage_manager or not self.uploader:
                results['errors'].append("Storage manager or uploader not available")
                return results
            
            upload_queue = self.storage_manager.get_upload_queue()
            
            for img_info in upload_queue:
                try:
                    location = self.uploader.upload(img_info['filepath'])
                    if location:
                        self.storage_manager.mark_as_uploaded(img_info['filename'])
                        results['uploaded'] += 1
                        
                        # Notify external systems
                        for callback in self.upload_callbacks:
                            try:
                                callback(img_info['filename'], location, 'force_upload')
                            except Exception as e:
                                self.logger.error(f"Error in upload callback: {e}")
                    else:
                        results['failed'] += 1
                        
                except Exception as e:
                    results['failed'] += 1
                    results['errors'].append(f"Error uploading {img_info['filename']}: {e}")
            
            return results
            
        except Exception as e:
            results['errors'].append(f"Force upload error: {e}")
            return results
    
    # Callback Management
    
    def add_capture_callback(self, callback: Callable):
        """Add a callback for image capture events."""
        self.capture_callbacks.append(callback)
    
    def add_upload_callback(self, callback: Callable):
        """Add a callback for upload events."""
        self.upload_callbacks.append(callback)
    
    def add_gpio_callback(self, callback: Callable):
        """Add a callback for GPIO trigger events."""
        self.gpio_callbacks.append(callback)
    
    def remove_capture_callback(self, callback: Callable):
        """Remove a capture callback."""
        if callback in self.capture_callbacks:
            self.capture_callbacks.remove(callback)
    
    def remove_upload_callback(self, callback: Callable):
        """Remove an upload callback."""
        if callback in self.upload_callbacks:
            self.upload_callbacks.remove(callback)
    
    def remove_gpio_callback(self, callback: Callable):
        """Remove a GPIO callback."""
        if callback in self.gpio_callbacks:
            self.gpio_callbacks.remove(callback)
    
    # Cleanup
    
    def cleanup(self):
        """Cleanup resources."""
        try:
            if gpio_service:
                gpio_service.cleanup()
            self.logger.info("Camera service manager cleanup completed")
        except Exception as e:
            self.logger.error(f"Error during cleanup: {e}")

# Global instance for easy access
camera_manager = None

def get_camera_manager() -> CameraServiceManager:
    """Get the global camera manager instance."""
    global camera_manager
    if camera_manager is None:
        camera_manager = CameraServiceManager()
    return camera_manager

def initialize_camera_service(max_images: int = 50, storage_dir: str = "images") -> CameraServiceManager:
    """Initialize the camera service manager."""
    global camera_manager
    camera_manager = CameraServiceManager(max_images=max_images, storage_dir=storage_dir)
    return camera_manager
