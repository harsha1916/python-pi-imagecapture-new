#!/usr/bin/env python3
"""
Example Integration of Camera Service with Access Control System
This demonstrates how to integrate the camera service into an access control system.
"""
import logging
import time
from datetime import datetime
from camera_service_module import get_camera_manager, initialize_camera_service

class AccessControlSystem:
    """
    Example Access Control System that integrates with the camera service.
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Initialize camera service
        self.camera_manager = initialize_camera_service(max_images=100, storage_dir="access_control_images")
        
        # Set up callbacks
        self._setup_camera_callbacks()
        
        # Access control state
        self.access_log = []
        self.authorized_users = {'user1', 'user2', 'admin'}
        
        self.logger.info("Access Control System initialized with camera service")
    
    def _setup_camera_callbacks(self):
        """Set up callbacks for camera events."""
        
        def on_image_captured(camera_id, filepath, trigger_type):
            """Handle image capture events."""
            timestamp = datetime.now()
            event = {
                'timestamp': timestamp,
                'camera_id': camera_id,
                'filepath': filepath,
                'trigger_type': trigger_type,
                'event_type': 'image_captured'
            }
            
            self.access_log.append(event)
            self.logger.info(f"Image captured: {camera_id} via {trigger_type} -> {filepath}")
            
            # You can add additional logic here, such as:
            # - Face recognition
            # - License plate recognition
            # - Access decision making
            # - Database logging
        
        def on_image_uploaded(filename, location, upload_type):
            """Handle image upload events."""
            timestamp = datetime.now()
            event = {
                'timestamp': timestamp,
                'filename': filename,
                'location': location,
                'upload_type': upload_type,
                'event_type': 'image_uploaded'
            }
            
            self.access_log.append(event)
            self.logger.info(f"Image uploaded: {filename} -> {location}")
        
        def on_gpio_trigger(camera_id, filepath, trigger_type):
            """Handle GPIO trigger events."""
            timestamp = datetime.now()
            event = {
                'timestamp': timestamp,
                'camera_id': camera_id,
                'filepath': filepath,
                'trigger_type': trigger_type,
                'event_type': 'gpio_trigger'
            }
            
            self.access_log.append(event)
            self.logger.info(f"GPIO trigger: {camera_id} -> {filepath}")
            
            # Example: Auto-capture on door sensor trigger
            if camera_id == 'camera_1':
                self._handle_door_sensor_trigger(filepath)
            elif camera_id == 'camera_2':
                self._handle_motion_sensor_trigger(filepath)
        
        # Register callbacks
        self.camera_manager.add_capture_callback(on_image_captured)
        self.camera_manager.add_upload_callback(on_image_uploaded)
        self.camera_manager.add_gpio_callback(on_gpio_trigger)
    
    def _handle_door_sensor_trigger(self, image_path):
        """Handle door sensor trigger (GPIO camera_1)."""
        self.logger.info(f"Door sensor triggered - image saved: {image_path}")
        
        # Example access control logic:
        # 1. Perform face recognition on the image
        # 2. Check against authorized users database
        # 3. Grant or deny access
        # 4. Log the access attempt
        
        # For demo purposes, we'll just log the event
        access_event = {
            'timestamp': datetime.now(),
            'event': 'door_access_attempt',
            'image_path': image_path,
            'status': 'logged'
        }
        
        self.access_log.append(access_event)
    
    def _handle_motion_sensor_trigger(self, image_path):
        """Handle motion sensor trigger (GPIO camera_2)."""
        self.logger.info(f"Motion sensor triggered - image saved: {image_path}")
        
        # Example security logic:
        # 1. Analyze the image for suspicious activity
        # 2. Send alerts if needed
        # 3. Log security events
        
        security_event = {
            'timestamp': datetime.now(),
            'event': 'motion_detected',
            'image_path': image_path,
            'status': 'logged'
        }
        
        self.access_log.append(security_event)
    
    # Access Control API Methods
    
    def grant_access(self, user_id: str, camera_id: str = 'camera_1') -> bool:
        """
        Grant access to a user and capture image.
        
        Args:
            user_id: User identifier
            camera_id: Camera to use for capture
            
        Returns:
            True if access granted successfully
        """
        try:
            if user_id not in self.authorized_users:
                self.logger.warning(f"Access denied for unauthorized user: {user_id}")
                return False
            
            # Capture image for access log
            image_path = self.camera_manager.capture_image(camera_id)
            
            if image_path:
                access_event = {
                    'timestamp': datetime.now(),
                    'user_id': user_id,
                    'camera_id': camera_id,
                    'image_path': image_path,
                    'event': 'access_granted',
                    'status': 'success'
                }
                
                self.access_log.append(access_event)
                self.logger.info(f"Access granted to {user_id} - image: {image_path}")
                return True
            else:
                self.logger.error(f"Failed to capture image for {user_id}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error granting access to {user_id}: {e}")
            return False
    
    def deny_access(self, user_id: str, reason: str, camera_id: str = 'camera_1') -> bool:
        """
        Deny access to a user and capture image.
        
        Args:
            user_id: User identifier
            reason: Reason for denial
            camera_id: Camera to use for capture
            
        Returns:
            True if denial logged successfully
        """
        try:
            # Capture image for security log
            image_path = self.camera_manager.capture_image(camera_id)
            
            access_event = {
                'timestamp': datetime.now(),
                'user_id': user_id,
                'camera_id': camera_id,
                'image_path': image_path,
                'event': 'access_denied',
                'reason': reason,
                'status': 'logged'
            }
            
            self.access_log.append(access_event)
            self.logger.warning(f"Access denied to {user_id} - reason: {reason} - image: {image_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error denying access to {user_id}: {e}")
            return False
    
    def get_access_log(self, limit: int = 50) -> list:
        """Get recent access log entries."""
        return self.access_log[-limit:] if self.access_log else []
    
    def get_camera_status(self) -> dict:
        """Get camera service status."""
        return self.camera_manager.get_system_status()
    
    def get_recent_images(self, limit: int = 10) -> list:
        """Get recent captured images."""
        return self.camera_manager.get_images()[:limit]
    
    def enable_gpio_monitoring(self, camera_id: str) -> bool:
        """Enable GPIO monitoring for a camera."""
        return self.camera_manager.toggle_gpio(camera_id, True)
    
    def disable_gpio_monitoring(self, camera_id: str) -> bool:
        """Disable GPIO monitoring for a camera."""
        return self.camera_manager.toggle_gpio(camera_id, False)
    
    def force_upload_images(self) -> dict:
        """Force upload of all pending images."""
        return self.camera_manager.force_upload()
    
    def cleanup(self):
        """Cleanup resources."""
        if self.camera_manager:
            self.camera_manager.cleanup()
        self.logger.info("Access Control System cleanup completed")

# Example usage
def main():
    """Example usage of the integrated access control system."""
    # Set up logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Initialize access control system
    access_control = AccessControlSystem()
    
    try:
        # Enable GPIO monitoring for automatic triggers
        access_control.enable_gpio_monitoring('camera_1')  # Door sensor
        access_control.enable_gpio_monitoring('camera_2')  # Motion sensor
        
        # Simulate some access control operations
        print("Access Control System running...")
        print("GPIO monitoring enabled for automatic triggers")
        
        # Example: Grant access to authorized user
        if access_control.grant_access('user1', 'camera_1'):
            print("Access granted to user1")
        
        # Example: Deny access to unauthorized user
        if access_control.deny_access('unauthorized_user', 'Not in authorized list', 'camera_1'):
            print("Access denied to unauthorized_user")
        
        # Show system status
        status = access_control.get_camera_status()
        print(f"Camera system status: {status}")
        
        # Show recent access log
        log = access_control.get_access_log(5)
        print(f"Recent access log: {len(log)} entries")
        
        # Keep system running
        print("System running... Press Ctrl+C to stop")
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\nShutting down...")
    finally:
        access_control.cleanup()

if __name__ == '__main__':
    main()
