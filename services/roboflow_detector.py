import os
import uuid
import cv2
import requests
import json
import base64

class RoboflowDetector:
    """
    Fire & Smoke Detection using Roboflow Local Inference Server
    2-class model: Fire, Smoke
    Connects to local Roboflow inference server on port 9001
    """
    
    def __init__(self, api_url="http://localhost:9001", api_key="kq6xgu07S1BTWybs5D0q", 
                 workspace="sakib-r4pa1", workflow_id="custom-workflow-4", 
                 opacity=0.99):
        self.api_url = api_url
        self.api_key = api_key
        self.workspace = workspace
        self.workflow_id = workflow_id
        self.opacity = opacity
        
        # Initialize HTTP session for local inference server
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json'
        })
        
        # Verify server connectivity
        try:
            # Try to reach the local inference server
            response = self.session.get(f"{api_url}/health", timeout=2)
            if response.status_code == 200:
                print(f"[Roboflow] ✅ Connected to local server: {api_url}")
            else:
                print(f"[Roboflow] ⚠️ Server at {api_url} exists but returned {response.status_code}")
        except requests.exceptions.ConnectionError:
            print(f"[Roboflow] ⚠️ Cannot reach local server at {api_url} - will attempt inference anyway")
        except Exception as e:
            print(f"[Roboflow] ⚠️ Server check error: {str(e)[:100]}")
        
        # Class colors (Fire and Smoke)
        self.class_colors = {
            'fire': (0, 0, 255),      # Red
            'smoke': (200, 200, 200),  # Gray
            'unknown': (0, 255, 255)   # Cyan
        }
        
        print("[Roboflow] Local Inference Server Client Initialized (2-class: Fire & Smoke)")
    
    def run_workflow(self, image_path, use_cache=True):
        """
        Run Roboflow workflow on image using local inference server (HTTP API)
        Returns: predictions list
        """
        try:
            print(f"[Roboflow] Running workflow on: {image_path}")
            
            # Load and encode image
            with open(image_path, 'rb') as f:
                image_data = f.read()
            image_base64 = base64.b64encode(image_data).decode('utf-8')
            
            # Prepare request to local inference server
            workflow_endpoint = f"{self.api_url}/run_workflow"
            
            payload = {
                "workspace": self.workspace,
                "workflow_id": self.workflow_id,
                "images": {
                    "image": {
                        "type": "base64",
                        "value": image_base64
                    }
                },
                "use_cache": use_cache,
                "api_key": self.api_key
            }
            
            print(f"[Roboflow] Calling: {workflow_endpoint}")
            response = self.session.post(workflow_endpoint, json=payload, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                print(f"[Roboflow] ✅ Workflow executed successfully!")
                
                # Parse predictions from result
                predictions = self._parse_predictions(result)
                return predictions
            else:
                print(f"[Roboflow] API returned status {response.status_code}")
                print(f"[Roboflow] Response: {response.text[:200]}")
                return []
            
        except FileNotFoundError:
            print(f"[Roboflow] Image not found: {image_path}")
            return []
        except requests.exceptions.Timeout:
            print(f"[Roboflow] Request timeout - server may be unavailable")
            return []
        except Exception as e:
            print(f"[Roboflow] Error: {str(e)[:150]}")
            return []
    
    def _parse_predictions(self, api_response):
        """
        Parse Roboflow workflow response
        Handle different output formats from custom workflow
        """
        predictions = []
        
        try:
            # Check if response has outputs with detections
            if 'outputs' in api_response:
                for output_name, output_data in api_response['outputs'].items():
                    if 'predictions' in output_data:
                        predictions_list = output_data['predictions']
                        if isinstance(predictions_list, list):
                            predictions.extend(predictions_list)
            
            # Also check top-level predictions
            if 'predictions' in api_response and isinstance(api_response['predictions'], list):
                predictions.extend(api_response['predictions'])
            
            return predictions
        except Exception as e:
            print(f"[Roboflow] Error parsing predictions: {e}")
            return []
    
    def predict_image(self, img_path, save_dir="static/results"):
        """
        Detect fire/smoke in image using Roboflow workflow
        Returns: annotated image path, detections list
        """
        os.makedirs(save_dir, exist_ok=True)
        
        # Read original image
        annotated_img = cv2.imread(img_path)
        if annotated_img is None:
            print(f"[Roboflow] Error reading image: {img_path}")
            return None, []
        
        frame_height, frame_width = annotated_img.shape[:2]
        
        # Run Roboflow workflow
        predictions = self.run_workflow(img_path, use_cache=True)
        
        detections = []
        
        # Process predictions and draw bounding boxes
        if predictions:
            for pred in predictions:
                try:
                    # Extract prediction data
                    x = pred.get('x', 0)
                    y = pred.get('y', 0)
                    width = pred.get('width', 0)
                    height = pred.get('height', 0)
                    confidence = pred.get('confidence', 0.0)
                    class_name = pred.get('class', 'fire')
                    
                    # Convert center coordinates to bounding box coordinates
                    x1 = max(0, int(x - width/2))
                    y1 = max(0, int(y - height/2))
                    x2 = min(frame_width, int(x + width/2))
                    y2 = min(frame_height, int(y + height/2))
                    
                    # Simple detection info (Fire or Smoke)
                    detection_info = {
                        "class": class_name,
                        "confidence": round(confidence, 4),
                        "bbox": [x1, y1, x2, y2]
                    }
                    
                    detections.append(detection_info)
                    
                    # Get color based on class
                    box_color = self.class_colors.get(class_name.lower(), self.class_colors['unknown'])
                    
                    cv2.rectangle(annotated_img, (x1, y1), (x2, y2), box_color, 3)
                    
                    # Simple label with class and confidence
                    label = f"{class_name}: {confidence:.2f}"
                    
                    label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
                    cv2.rectangle(annotated_img, (x1, y1 - label_size[1] - 10), 
                                (x1 + label_size[0], y1), box_color, -1)
                    cv2.putText(annotated_img, label, (x1, y1 - 5), 
                              cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                    
                except Exception as e:
                    print(f"[Roboflow] Error processing prediction: {e}")
                    continue
        
        # Save annotated image
        out_name = f"{uuid.uuid4().hex}.jpg"
        out_path = os.path.join(save_dir, out_name)
        cv2.imwrite(out_path, annotated_img)
        
        return out_path.replace("\\", "/"), detections
    
    def predict_frame(self, frame_bgr, image_path=None):
        """
        Detect fire/smoke in frame using Roboflow
        For real-time performance, save frame temporarily and use API
        Returns: annotated frame, detections list
        """
        try:
            # Create temporary file for frame
            temp_path = "/tmp/roboflow_frame.jpg"
            cv2.imwrite(temp_path, frame_bgr)
            
            # Run workflow on frame
            predictions = self.run_workflow(temp_path, use_cache=False)
            
            # Clean up temp file
            try:
                os.remove(temp_path)
            except:
                pass
            
            # Process frame with annotations
            annotated = frame_bgr.copy()
            frame_height, frame_width = frame_bgr.shape[:2]
            detections = []
            
            if predictions:
                for pred in predictions:
                    try:
                        x = pred.get('x', 0)
                        y = pred.get('y', 0)
                        width = pred.get('width', 0)
                        height = pred.get('height', 0)
                        confidence = pred.get('confidence', 0.0)
                        class_name = pred.get('class', 'fire')
                        
                        # Convert coordinates
                        x1 = max(0, int(x - width/2))
                        y1 = max(0, int(y - height/2))
                        x2 = min(frame_width, int(x + width/2))
                        y2 = min(frame_height, int(y + height/2))
                        
                        # Simple detection info (Fire or Smoke only)
                        detection_info = {
                            "class": class_name,
                            "confidence": round(confidence, 4),
                            "bbox": [x1, y1, x2, y2]
                        }
                        
                        detections.append(detection_info)
                        
                        # Get color based on class
                        box_color = self.class_colors.get(class_name.lower(), self.class_colors['unknown'])
                        
                        cv2.rectangle(annotated, (x1, y1), (x2, y2), box_color, 3)
                        
                        # Simple label with class and confidence
                        label = f"{class_name}: {confidence:.2f}"
                        
                        label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
                        cv2.rectangle(annotated, (x1, y1 - label_size[1] - 10), 
                                    (x1 + label_size[0], y1), box_color, -1)
                        cv2.putText(annotated, label, (x1, y1 - 5), 
                                  cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                        
                    except Exception as e:
                        print(f"[Roboflow] Error processing frame prediction: {e}")
                        continue
            
            return annotated, detections
            
        except Exception as e:
            print(f"[Roboflow] Error in predict_frame: {e}")
            return frame_bgr, []
