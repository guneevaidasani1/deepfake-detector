import cv2
import numpy as np
import os

class FaceExtractor:
    """
    Extracts faces from frames using OpenCV's Haar Cascade classifier.
    Falls back to center cropping if no face is detected or model is unavailable.
    """
    
    def __init__(self, use_dnn=False):
        """
        Initialize FaceExtractor.
        Args:
            use_dnn: If True, uses DNN model (not implemented yet, reserved for future).
                     Currently uses Haar Cascades for speed and standard dependency.
        """
        self.use_dnn = use_dnn
        self.classifier = None
        
        # Try to load Haar cascade from OpenCV data
        try:
            cascade_path = os.path.join(cv2.data.haarcascades, 'haarcascade_frontalface_default.xml')
            if os.path.exists(cascade_path):
                self.classifier = cv2.CascadeClassifier(cascade_path)
            else:
                print(f"Warning: Haar cascade not found at {cascade_path}. Face detection will fall back to center crop.")
        except Exception as e:
            print(f"Warning: Could not initialize face detector: {e}")

    def extract_face(self, frame, target_size=(224, 224), margin=0.2):
        """
        Detects and crops face from frame.
        Args:
            frame: Numpy array (H, W, C) in RGB format.
            target_size: Tuple (width, height) for output resize.
            margin: Percentage of extra margin to add around the face.
            
        Returns:
            Resized face image (np.array).
        """
        # Convert to BGR for OpenCV (if needed, but Haar works on grayscale)
        # Assuming input is RGB (as per our video_dataset.py) => convert to GRAY for detection
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
        
        face_coords = None
        
        if self.classifier:
            faces = self.classifier.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(30, 30),
                flags=cv2.CASCADE_SCALE_IMAGE
            )
            
            if len(faces) > 0:
                # Pick the largest face
                faces = sorted(faces, key=lambda x: x[2] * x[3], reverse=True)
                face_coords = faces[0]  # (x, y, w, h)
        
        if face_coords is not None:
            x, y, w, h = face_coords
            
            # Add margin
            m = int(w * margin)
            x = max(0, x - m)
            y = max(0, y - m)
            w = min(frame.shape[1] - x, w + 2*m)
            h = min(frame.shape[0] - y, h + 2*m)
            
            face = frame[y:y+h, x:x+w]
        else:
            # Fallback: Center Crop
            h, w, _ = frame.shape
            min_dim = min(h, w)
            
            start_x = (w - min_dim) // 2
            start_y = (h - min_dim) // 2
            
            face = frame[start_y:start_y+min_dim, start_x:start_x+min_dim]
            
        # Resize to target size
        try:
            resized_face = cv2.resize(face, target_size, interpolation=cv2.INTER_AREA)
        except Exception:
            # In case of any weird empty slice
            resized_face = cv2.resize(frame, target_size, interpolation=cv2.INTER_AREA)
            
        return resized_face
