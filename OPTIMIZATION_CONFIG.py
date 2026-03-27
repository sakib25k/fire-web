"""
OPTIMIZATION_CONFIG.py
Quick configuration file for fine-tuning detection performance

Use this file to quickly adjust detection parameters without editing multiple files.
"""

# ===========================================
# DETECTION THRESHOLDS
# ===========================================
class DetectionConfig:
    """Confidence thresholds for different pipeline stages"""
    
    # Image detection (highest quality)
    IMAGE_CONF_THRESHOLD = 0.25
    IMAGE_IOU_THRESHOLD = 0.40
    
    # Video detection  
    VIDEO_CONF_THRESHOLD = 0.20
    VIDEO_IOU_THRESHOLD = 0.40
    
    # Live detection (real-time, most important)
    LIVE_CONF_THRESHOLD = 0.20      # ← Lower = more detections
    LIVE_IOU_THRESHOLD = 0.40
    LIVE_POSTFILTER_CONF = 0.45     # Secondary filter (after model)


# ===========================================
# CAMERA SETTINGS
# ===========================================
class CameraConfig:
    """Camera optimization parameters"""
    
    # Frame rate and skipping
    CAMERA_FPS = 30                 # Input FPS from camera (higher = better)
    FRAME_SKIP = 2                  # Process every Nth frame (1=all, 2=every 2nd)
    BUFFER_SIZE = 1                 # Reduce frame lag (lower = fresher frames)
    
    # Resolution
    FRAME_WIDTH = 640               # Width (don't change, YOLO trained on this)
    FRAME_HEIGHT = 480              # Height (don't change)
    
    # Special options
    FLIP_CAMERA = False             # Set True if laptop camera is mirrored
    CLIP_FPS = 20                   # FPS for alert video clips (higher = smoother)


# ===========================================
# BRIGHTNESS/CONTRAST ADAPTATION
# ===========================================
class BrightnessConfig:
    """Adaptive preprocessing based on lighting conditions"""
    
    # CLAHE strength (stronger = more detail but more noise)
    CLAHE_CLIP_LIMIT = 2.0          # Range: 1.5-3.0 (higher = more aggressive)
    CLAHE_GRID_SIZE = 8             # Range: 4-16 (smaller = finer details)
    
    # Adaptive adjustment by brightness level
    DARK_THRESHOLD = 80             # Brightness below this = dark environment
    BRIGHT_THRESHOLD = 180          # Brightness above this = bright environment
    
    # Dark mode adjustments
    DARK_CONTRAST = 1.3             # Increase contrast (1.2-1.5)
    DARK_BRIGHTNESS = 25            # Add brightness (+15 to +35)
    
    # Bright mode adjustments
    BRIGHT_CONTRAST = 1.1           # Slight contrast increase (1.0-1.2)
    BRIGHT_BRIGHTNESS = -15         # Reduce glare (-10 to -25)
    
    # Bilateral filter (noise reduction)
    BILATERAL_DIAMETER = 5          # Kernel size (5-9)
    BILATERAL_SIGMA_COLOR = 50      # Color space range
    BILATERAL_SIGMA_SPACE = 50      # Spatial range


# ===========================================
# STREAMING OPTIMIZATION
# ===========================================
class StreamingConfig:
    """Video stream encoding and bandwidth optimization"""
    
    # JPEG quality levels
    QUALITY_WITH_DETECTIONS = 80    # When objects detected
    QUALITY_NO_DETECTIONS = 65      # When nothing detected (save bandwidth)
    
    # Stream updates
    STREAM_INTERVAL = 30            # ms between frame updates


# ===========================================
# ALERT SETTINGS
# ===========================================
class AlertConfig:
    """Alert timing and behavior"""
    
    COOLDOWN_SECONDS = 300          # Seconds between identical alerts
    ALERT_FRAME_INTERVAL = 10       # Process alert every Nth frame
    CLIP_DURATION = 5               # Seconds of video to save in clips


# ===========================================
# MODEL ACCELERATION
# ===========================================
class ModelConfig:
    """Model inference acceleration settings"""
    
    # GPU usage (set True if CUDA available)
    USE_GPU = True                  # Auto-detects CUDA, falls back to CPU
    
    # Precision mode
    USE_FP16 = True                 # Half precision (2x faster, slight acc loss)
    USE_TF32 = False                # TensorFloat32 (older GPUs)


# ===========================================
# HELPER FUNCTION: Apply config to app
# ===========================================
def apply_optimization_config(app_module):
    """
    Apply this config to your app.py
    Usage in app.py:
        from OPTIMIZATION_CONFIG import *
        apply_optimization_config(locals())
    """
    import os
    
    # Update detector configs
    app_module['detector_image'].conf = DetectionConfig.IMAGE_CONF_THRESHOLD
    app_module['detector_video'].conf = DetectionConfig.VIDEO_CONF_THRESHOLD
    app_module['detector_live'].conf = DetectionConfig.LIVE_CONF_THRESHOLD


# ===========================================
# PROFILE: SPEED FOCUSED
# ===========================================
class SpeedProfile:
    """Optimize for maximum speed (on weak hardware)"""
    FRAME_SKIP = 3
    CAMERA_FPS = 20
    CLAHE_CLIP_LIMIT = 1.5
    QUALITY_NO_DETECTIONS = 50
    LIVE_CONF_THRESHOLD = 0.25


# ===========================================
# PROFILE: ACCURACY FOCUSED
# ===========================================
class AccuracyProfile:
    """Optimize for maximum accuracy (uses more resources)"""
    FRAME_SKIP = 1
    CAMERA_FPS = 30
    CLAHE_CLIP_LIMIT = 3.0
    QUALITY_NO_DETECTIONS = 75
    LIVE_CONF_THRESHOLD = 0.15


# ===========================================
# PROFILE: BALANCED (DEFAULT)
# ===========================================
class BalancedProfile:
    """Balanced between speed and accuracy (recommended)"""
    FRAME_SKIP = 2
    CAMERA_FPS = 30
    CLAHE_CLIP_LIMIT = 2.0
    QUALITY_NO_DETECTIONS = 65
    LIVE_CONF_THRESHOLD = 0.20


# Example usage in app.py:
if __name__ == "__main__":
    print("🚀 Detection Optimization Config")
    print("\nCurrent Settings:")
    print(f"  Frame Skip: {CameraConfig.FRAME_SKIP}")
    print(f"  Camera FPS: {CameraConfig.CAMERA_FPS}")
    print(f"  Live Confidence: {DetectionConfig.LIVE_CONF_THRESHOLD}")
    print(f"  CLAHE Strength: {BrightnessConfig.CLAHE_CLIP_LIMIT}")
    print(f"\nAvailable Profiles: SpeedProfile, AccuracyProfile, BalancedProfile")
