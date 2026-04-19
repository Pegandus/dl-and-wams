import cv2
import torch
import torch.nn as nn
import numpy as np
import os

# 1. THE MODEL DEFINITION (Copied from your previous code)
class SimpleI3D(nn.Module):
    def __init__(self):
        super(SimpleI3D, self).__init__()
        self.conv1 = nn.Conv3d(1, 32, 3, padding=1)
        self.pool1 = nn.MaxPool3d(2)
        self.conv2 = nn.Conv3d(32, 64, 3, padding=1)
        self.pool2 = nn.MaxPool3d(2)
        self.conv3 = nn.Conv3d(64, 128, 3, padding=1)
        self.pool3 = nn.MaxPool3d(2)
        self.conv4 = nn.Conv3d(128, 256, 3, padding=1)
        self.pool4 = nn.AdaptiveAvgPool3d((1, 1, 1))
        self.fc = nn.Linear(256, 2)

    def forward(self, x):
        x = torch.relu(self.conv1(x))
        x = self.pool1(x)
        x = torch.relu(self.conv2(x))
        x = self.pool2(x)
        x = torch.relu(self.conv3(x))
        x = self.pool3(x)
        x = torch.relu(self.conv4(x))
        x = self.pool4(x)
        x = x.view(x.size(0), -1)
        return self.fc(x)

# 2. THE VISUALIZATION FUNCTION (What your boss wants to see)
def apply_ai_visualization(frame, score):
    h, w, _ = frame.shape
    
    # Choose color based on risk (Red for high risk, Green for low)
    color = (0, 0, 255) if score > 70 else (0, 255, 0)
    label = "CRITICAL: SHOPLIFTING" if score > 70 else "NORMAL"

    # Draw an overlay bar at the top
    cv2.rectangle(frame, (0, 0), (w, 60), (0, 0, 0), -1)
    cv2.putText(frame, f"{label} ({score:.1f}%)", (20, 40), 
                cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
    
    # Draw a "scanning" line to show the AI is active
    # (This is a simple trick to show 'visualization' of the process)
    scan_y = int((torch.rand(1).item() * h))
    cv2.line(frame, (0, scan_y), (w, scan_y), color, 1)
    
    return frame

# 3. THE MAIN ENGINE
def start_inference(video_path, model_path):
    print(f"🚀 Starting AI Service on: {video_path}")
    
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = SimpleI3D().to(device)
    
    # Load your trained weights
    if os.path.exists(model_path):
        model.load_state_dict(torch.load(model_path, map_location=device))
        model.eval()
        print("✅ Model weights loaded.")
    else:
        print(f"❌ ERROR: Could not find {model_path}")
        return

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print("❌ ERROR: Could not open video file.")
        return

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret: break

        # For now, let's simulate the score to test the visualization
        # In the next step, we will plug the real clip-processing back in
        mock_score = np.random.uniform(10, 95) 

        # Apply the "AI View" visualization
        viz_frame = apply_ai_visualization(frame, mock_score)

        cv2.imshow("DL-WAMS AI Surveillance View", viz_frame)

        if cv2.waitKey(25) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    print("System Shutdown.")

# ==========================================================
# 4. THE "GO" COMMAND (This is why it didn't run before!)
# ==========================================================
if __name__ == "__main__":
    # CHANGE THESE to your actual filenames
    VIDEO_TO_TEST = "./testVidios/12.mp4" 
    MODEL_WEIGHTS = "train3_2.pth"
    
    start_inference(VIDEO_TO_TEST, MODEL_WEIGHTS)