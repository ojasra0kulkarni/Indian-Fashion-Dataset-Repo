import os
import io
import torch
import torch.nn as nn
from flask import Flask, request, jsonify, render_template
from PIL import Image
import torchvision.transforms as transforms
import torch.nn.functional as F

app = Flask(__name__)
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
CLASSES = ['denim', 'leather', 'silk', 'wool']

# -----------------------
# MODEL DEFINITION
# -----------------------
class ImprovedFabricCNN(nn.Module):
    def __init__(self, num_classes=4):
        super(ImprovedFabricCNN, self).__init__()

        # Block 1
        self.conv1 = nn.Conv2d(3, 32, 3, padding=1)
        self.bn1 = nn.BatchNorm2d(32)
        self.conv2 = nn.Conv2d(32, 32, 3, padding=1)
        self.bn2 = nn.BatchNorm2d(32)
        
        # Block 2
        self.conv3 = nn.Conv2d(32, 64, 3, padding=1)
        self.bn3 = nn.BatchNorm2d(64)
        self.conv4 = nn.Conv2d(64, 64, 3, padding=1)
        self.bn4 = nn.BatchNorm2d(64)

        # Block 3
        self.conv5 = nn.Conv2d(64, 128, 3, padding=1)
        self.bn5 = nn.BatchNorm2d(128)
        self.conv6 = nn.Conv2d(128, 128, 3, padding=1)
        self.bn6 = nn.BatchNorm2d(128)

        # Block 4
        self.conv7 = nn.Conv2d(128, 256, 3, padding=1)
        self.bn7 = nn.BatchNorm2d(256)
        self.conv8 = nn.Conv2d(256, 256, 3, padding=1)
        self.bn8 = nn.BatchNorm2d(256)

        self.pool = nn.MaxPool2d(2, 2)
        
        self.global_avg_pool = nn.AdaptiveAvgPool2d((1, 1))

        self.fc1 = nn.Linear(256, 128)
        self.dropout = nn.Dropout(0.5)
        self.fc2 = nn.Linear(128, num_classes)

    def forward(self, x):
        x = torch.relu(self.bn1(self.conv1(x)))
        x = self.pool(torch.relu(self.bn2(self.conv2(x))))

        x = torch.relu(self.bn3(self.conv3(x)))
        x = self.pool(torch.relu(self.bn4(self.conv4(x))))

        x = torch.relu(self.bn5(self.conv5(x)))
        x = self.pool(torch.relu(self.bn6(self.conv6(x))))

        x = torch.relu(self.bn7(self.conv7(x)))
        x = self.pool(torch.relu(self.bn8(self.conv8(x))))

        x = self.global_avg_pool(x)
        x = x.view(x.size(0), -1)

        x = torch.relu(self.fc1(x))
        x = self.dropout(x)
        x = self.fc2(x)

        return x

# Initialize and load model
model = ImprovedFabricCNN(num_classes=4).to(DEVICE)
model_path = os.path.join(os.path.dirname(__file__), "fabric_model_improved_best.pth")
if os.path.exists(model_path):
    model.load_state_dict(torch.load(model_path, map_location=DEVICE))
    print("Model loaded successfully.")
else:
    print(f"Warning: Model weights not found at {model_path}")

model.eval()

# -----------------------
# TRANSFORMS
# -----------------------
val_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

def predict_image(image_bytes):
    try:
        image = Image.open(io.BytesIO(image_bytes)).convert('RGB')
        tensor = val_transform(image).unsqueeze(0).to(DEVICE)
        
        with torch.no_grad():
            outputs = model(tensor)
            probabilities = F.softmax(outputs, dim=1)[0] * 100
            
        probs_dict = {CLASSES[i]: float(probabilities[i]) for i in range(len(CLASSES))}
        predicted_class = CLASSES[torch.argmax(outputs, 1).item()]
        
        return {
            "success": True,
            "prediction": predicted_class,
            "probabilities": probs_dict
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    if 'file' not in request.files:
        return jsonify({"success": False, "error": "No file part in the request"}), 400
        
    file = request.files['file']
    if file.filename == '':
        return jsonify({"success": False, "error": "No selected file"}), 400
        
    if file:
        img_bytes = file.read()
        result = predict_image(img_bytes)
        return jsonify(result)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
