import torch
import torch.nn as nn
import torch.optim as optim
from torchvision import datasets, transforms
from torch.utils.data import DataLoader
import os
from torch.optim.lr_scheduler import ReduceLROnPlateau

# -----------------------
# CONFIG
# -----------------------
DATA_DIR = "dataset_merged_split"
BATCH_SIZE = 32
LR = 1e-3
EPOCHS = 30 # Increased epochs since we have LR scheduling
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

# -----------------------
# TRANSFORMS
# -----------------------
# Added ColorJitter and Normalization for better generalizability
train_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.RandomHorizontalFlip(),
    transforms.RandomRotation(15),
    transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

val_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

# -----------------------
# DATA LOADERS
# -----------------------
train_data = datasets.ImageFolder(os.path.join(DATA_DIR, "train"), transform=train_transform)
val_data = datasets.ImageFolder(os.path.join(DATA_DIR, "val"), transform=val_transform)

train_loader = DataLoader(train_data, batch_size=BATCH_SIZE, shuffle=True)
val_loader = DataLoader(val_data, batch_size=BATCH_SIZE)

print("Classes:", train_data.classes)

# -----------------------
# MODEL (IMPROVED ARCHITECTURE)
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

        # Block 4 (Added for deeper feature extraction)
        self.conv7 = nn.Conv2d(128, 256, 3, padding=1)
        self.bn7 = nn.BatchNorm2d(256)
        self.conv8 = nn.Conv2d(256, 256, 3, padding=1)
        self.bn8 = nn.BatchNorm2d(256)

        self.pool = nn.MaxPool2d(2, 2)
        
        # Global Average Pooling to reduce massive parameter count in FC layer
        self.global_avg_pool = nn.AdaptiveAvgPool2d((1, 1))

        self.fc1 = nn.Linear(256, 128)
        self.dropout = nn.Dropout(0.5)
        self.fc2 = nn.Linear(128, num_classes)

    def forward(self, x):
        # Block 1: 224 -> 112
        x = torch.relu(self.bn1(self.conv1(x)))
        x = self.pool(torch.relu(self.bn2(self.conv2(x))))

        # Block 2: 112 -> 56
        x = torch.relu(self.bn3(self.conv3(x)))
        x = self.pool(torch.relu(self.bn4(self.conv4(x))))

        # Block 3: 56 -> 28
        x = torch.relu(self.bn5(self.conv5(x)))
        x = self.pool(torch.relu(self.bn6(self.conv6(x))))

        # Block 4: 28 -> 14
        x = torch.relu(self.bn7(self.conv7(x)))
        x = self.pool(torch.relu(self.bn8(self.conv8(x))))

        # GAP: 14x14 -> 1x1
        x = self.global_avg_pool(x)
        x = x.view(x.size(0), -1)

        x = torch.relu(self.fc1(x))
        x = self.dropout(x)
        x = self.fc2(x)

        return x


model = ImprovedFabricCNN(num_classes=4).to(DEVICE)

# -----------------------
# LOSS + OPTIMIZER
# -----------------------
criterion = nn.CrossEntropyLoss()
# Added weight decay (L2 regularization)
optimizer = optim.Adam(model.parameters(), lr=LR, weight_decay=1e-4)

# Added learning rate scheduler
scheduler = ReduceLROnPlateau(optimizer, mode='max', factor=0.5, patience=3)

# -----------------------
# TRAIN FUNCTION
# -----------------------
def train():
    model.train()
    total_loss = 0
    correct = 0
    total = 0

    for images, labels in train_loader:
        images, labels = images.to(DEVICE), labels.to(DEVICE)

        outputs = model(images)
        loss = criterion(outputs, labels)

        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        total_loss += loss.item()

        _, preds = torch.max(outputs, 1)
        correct += (preds == labels).sum().item()
        total += labels.size(0)

    acc = 100 * correct / total
    return total_loss / len(train_loader), acc


# -----------------------
# VALIDATION FUNCTION
# -----------------------
def validate():
    model.eval()
    correct = 0
    total = 0
    val_loss = 0

    with torch.no_grad():
        for images, labels in val_loader:
            images, labels = images.to(DEVICE), labels.to(DEVICE)

            outputs = model(images)
            loss = criterion(outputs, labels)
            val_loss += loss.item()
            
            _, preds = torch.max(outputs, 1)

            correct += (preds == labels).sum().item()
            total += labels.size(0)

    acc = 100 * correct / total
    return val_loss / len(val_loader), acc


# -----------------------
# TRAIN LOOP
# -----------------------
best_val_acc = 0.0

for epoch in range(EPOCHS):
    train_loss, train_acc = train()
    val_loss, val_acc = validate()

    print(f"Epoch [{epoch+1}/{EPOCHS}] "
          f"Loss: {train_loss:.4f} "
          f"Train Acc: {train_acc:.2f}% "
          f"Val Loss: {val_loss:.4f} "
          f"Val Acc: {val_acc:.2f}%")
          
    # Step scheduler based on validation accuracy
    scheduler.step(val_acc)
    
    # Save best model
    if val_acc > best_val_acc:
        best_val_acc = val_acc
        torch.save(model.state_dict(), "fabric_model_improved_best.pth")
        print("  -> Best model saved!")

print(f"\nTraining complete. Best Validation Accuracy: {best_val_acc:.2f}%")
