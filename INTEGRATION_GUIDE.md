# Camera Service Integration Guide

This guide explains how to integrate the camera service into your access control system.

## Quick Start

### 1. Basic Integration

```python
from camera_service_module import get_camera_manager

# Get the camera manager instance
camera_manager = get_camera_manager()

# Capture an image
image_path = camera_manager.capture_image('camera_1')

# Get system status
status = camera_manager.get_system_status()
```

### 2. Advanced Integration with Callbacks

```python
from camera_service_module import initialize_camera_service

# Initialize with custom settings
camera_manager = initialize_camera_service(max_images=100, storage_dir="my_images")

# Set up callbacks for events
def on_image_captured(camera_id, filepath, trigger_type):
    print(f"Image captured: {camera_id} -> {filepath}")

def on_image_uploaded(filename, location, upload_type):
    print(f"Image uploaded: {filename} -> {location}")

def on_gpio_trigger(camera_id, filepath, trigger_type):
    print(f"GPIO trigger: {camera_id} -> {filepath}")

# Register callbacks
camera_manager.add_capture_callback(on_image_captured)
camera_manager.add_upload_callback(on_image_uploaded)
camera_manager.add_gpio_callback(on_gpio_trigger)
```

## API Reference

### CameraServiceManager Class

#### Methods

- `capture_image(camera_id)` - Capture image from specified camera
- `get_images()` - Get list of all stored images
- `get_upload_queue()` - Get list of images pending upload
- `get_system_status()` - Get current system status
- `toggle_gpio(camera_id, enabled)` - Toggle GPIO monitoring
- `force_upload()` - Force upload of all queued images

#### Callback Methods

- `add_capture_callback(callback)` - Add callback for image capture events
- `add_upload_callback(callback)` - Add callback for upload events
- `add_gpio_callback(callback)` - Add callback for GPIO trigger events

### Callback Function Signatures

```python
def capture_callback(camera_id: str, filepath: str, trigger_type: str):
    """Called when an image is captured."""
    pass

def upload_callback(filename: str, location: str, upload_type: str):
    """Called when an image is uploaded."""
    pass

def gpio_callback(camera_id: str, filepath: str, trigger_type: str):
    """Called when GPIO trigger occurs."""
    pass
```

## Integration Examples

### Example 1: Simple Access Control

```python
from camera_service_module import get_camera_manager

class SimpleAccessControl:
    def __init__(self):
        self.camera = get_camera_manager()
    
    def grant_access(self, user_id):
        # Capture image for access log
        image_path = self.camera.capture_image('camera_1')
        print(f"Access granted to {user_id}, image: {image_path}")
        return True
```

### Example 2: Security System with GPIO

```python
from camera_service_module import initialize_camera_service

class SecuritySystem:
    def __init__(self):
        self.camera = initialize_camera_service()
        self.camera.add_gpio_callback(self.on_security_trigger)
        self.camera.enable_gpio_monitoring('camera_1')
    
    def on_security_trigger(self, camera_id, filepath, trigger_type):
        print(f"Security alert: {camera_id} triggered!")
        # Send alert, log event, etc.
```

### Example 3: Multi-Camera System

```python
from camera_service_module import get_camera_manager

class MultiCameraSystem:
    def __init__(self):
        self.camera = get_camera_manager()
        self.cameras = ['camera_1', 'camera_2']
    
    def capture_all_cameras(self):
        images = {}
        for camera_id in self.cameras:
            image_path = self.camera.capture_image(camera_id)
            if image_path:
                images[camera_id] = image_path
        return images
```

## Configuration

### Environment Variables

Set these environment variables or they will be set automatically:

```bash
export GPIO_ENABLED=true
export GPIO_CAMERA_1_PIN=18
export GPIO_CAMERA_2_PIN=19
```

### Camera Configuration

Update `config.py` with your camera settings:

```python
CAMERA_1_IP = "192.168.1.201"
CAMERA_2_IP = "192.168.1.202"
CAMERA_USERNAME = "admin"
CAMERA_PASSWORD = "your_password"
```

## File Structure

```
your_access_control_project/
├── camera_service_module.py          # Main camera service module
├── access_control_integration_example.py  # Example integration
├── config.py                         # Camera configuration
├── capture_service.py                # Camera capture logic
├── uploader.py                       # Image upload logic
├── local_storage.py                  # Local storage management
├── gpio_service.py                   # GPIO control
├── logging_config.py                 # Logging setup
└── requirements.txt                  # Dependencies
```

## Dependencies

Make sure to install these packages:

```bash
pip install opencv-python requests flask flask-cors RPi.GPIO
```

## GPIO Integration

### Pin Configuration

- Camera 1: GPIO Pin 18 (Physical Pin 12)
- Camera 2: GPIO Pin 19 (Physical Pin 35)
- Trigger: Pull pin LOW (connect to GND)

### GPIO Callbacks

```python
def on_door_sensor_trigger(camera_id, filepath, trigger_type):
    if camera_id == 'camera_1':
        # Handle door sensor trigger
        print("Door opened - capturing image")
        # Your access control logic here
```

## Error Handling

```python
try:
    camera_manager = get_camera_manager()
    image_path = camera_manager.capture_image('camera_1')
    if image_path:
        print(f"Image captured: {image_path}")
    else:
        print("Failed to capture image")
except Exception as e:
    print(f"Camera service error: {e}")
```

## Cleanup

Always cleanup resources when shutting down:

```python
def shutdown():
    if camera_manager:
        camera_manager.cleanup()
```

## Troubleshooting

### Common Issues

1. **GPIO not available**: Check environment variables and user permissions
2. **Camera connection failed**: Verify camera IP addresses and credentials
3. **Upload failed**: Check internet connection and S3 configuration

### Debug Mode

Enable debug logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Support

For issues or questions, check the logs and ensure all dependencies are installed correctly.
