#!/usr/bin/env python3
"""
Minimal Integration Template for Access Control System
Copy this template and modify it for your specific access control needs.
"""
import logging
from camera_service_module import get_camera_manager

class YourAccessControlSystem:
    """
    Template for integrating camera service with your access control system.
    Modify this class according to your specific requirements.
    """
    
    def __init__(self):
        # Set up logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        # Initialize camera service
        self.camera_manager = get_camera_manager()
        
        # Set up callbacks (optional)
        self._setup_callbacks()
        
        # Your access control variables
        self.authorized_users = set()  # Add your authorized users here
        self.access_log = []
        
        self.logger.info("Access Control System initialized")
    
    def _setup_callbacks(self):
        """Set up camera event callbacks (optional)."""
        
        def on_image_captured(camera_id, filepath, trigger_type):
            """Called when an image is captured."""
            self.logger.info(f"Image captured: {camera_id} -> {filepath}")
            # Add your logic here (e.g., face recognition, database logging)
        
        def on_gpio_trigger(camera_id, filepath, trigger_type):
            """Called when GPIO trigger occurs."""
            self.logger.info(f"GPIO trigger: {camera_id} -> {filepath}")
            # Add your logic here (e.g., door sensor, motion detection)
        
        # Register callbacks
        self.camera_manager.add_capture_callback(on_image_captured)
        self.camera_manager.add_gpio_callback(on_gpio_trigger)
    
    # Your Access Control Methods
    
    def grant_access(self, user_id):
        """Grant access to a user and capture image."""
        try:
            # Capture image for access log
            image_path = self.camera_manager.capture_image('camera_1')
            
            if image_path:
                # Log the access event
                access_event = {
                    'user_id': user_id,
                    'image_path': image_path,
                    'timestamp': self.camera_manager.get_system_status()['last_check']
                }
                self.access_log.append(access_event)
                
                self.logger.info(f"Access granted to {user_id}")
                return True
            else:
                self.logger.error(f"Failed to capture image for {user_id}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error granting access: {e}")
            return False
    
    def deny_access(self, user_id, reason):
        """Deny access to a user and capture image."""
        try:
            # Capture image for security log
            image_path = self.camera_manager.capture_image('camera_1')
            
            if image_path:
                # Log the denial event
                denial_event = {
                    'user_id': user_id,
                    'reason': reason,
                    'image_path': image_path,
                    'timestamp': self.camera_manager.get_system_status()['last_check']
                }
                self.access_log.append(denial_event)
                
                self.logger.warning(f"Access denied to {user_id}: {reason}")
                return True
            else:
                self.logger.error(f"Failed to capture image for denial log")
                return False
                
        except Exception as e:
            self.logger.error(f"Error denying access: {e}")
            return False
    
    def enable_automatic_capture(self):
        """Enable GPIO monitoring for automatic image capture."""
        try:
            # Enable GPIO monitoring for camera 1 (door sensor)
            success1 = self.camera_manager.toggle_gpio('camera_1', True)
            
            # Enable GPIO monitoring for camera 2 (motion sensor)
            success2 = self.camera_manager.toggle_gpio('camera_2', True)
            
            if success1 and success2:
                self.logger.info("Automatic capture enabled for both cameras")
                return True
            else:
                self.logger.warning("Failed to enable automatic capture for some cameras")
                return False
                
        except Exception as e:
            self.logger.error(f"Error enabling automatic capture: {e}")
            return False
    
    def get_system_status(self):
        """Get current system status."""
        camera_status = self.camera_manager.get_system_status()
        
        return {
            'camera_status': camera_status,
            'access_log_count': len(self.access_log),
            'authorized_users_count': len(self.authorized_users)
        }
    
    def get_recent_images(self, count=10):
        """Get recent captured images."""
        return self.camera_manager.get_images()[:count]
    
    def cleanup(self):
        """Cleanup resources."""
        if self.camera_manager:
            self.camera_manager.cleanup()
        self.logger.info("Access Control System cleanup completed")

# Example usage
def main():
    """Example usage of the access control system."""
    
    # Initialize your access control system
    access_control = YourAccessControlSystem()
    
    try:
        # Enable automatic capture (GPIO triggers)
        access_control.enable_automatic_capture()
        
        # Example: Grant access to a user
        if access_control.grant_access("user123"):
            print("Access granted successfully")
        
        # Example: Deny access to unauthorized user
        if access_control.deny_access("unauthorized_user", "Not in authorized list"):
            print("Access denial logged")
        
        # Show system status
        status = access_control.get_system_status()
        print(f"System status: {status}")
        
        # Show recent images
        images = access_control.get_recent_images(5)
        print(f"Recent images: {len(images)} found")
        
        print("Access Control System running...")
        print("GPIO monitoring enabled - system will automatically capture images on triggers")
        
        # Keep system running
        import time
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\nShutting down...")
    finally:
        access_control.cleanup()

if __name__ == '__main__':
    main()
