import json
import matplotlib.pyplot as plt
import os

# Get current file directory (public/ml/)
base_dir = os.path.dirname(__file__)

history_path = os.path.join(base_dir, "training_history.json")

if not os.path.exists(history_path):
    print("❌ training_history.json not found!")
    print("Run 1_train_model.py first.")
    exit()

with open(history_path, "r") as f:
    history = json.load(f)

train_acc = history['accuracy']
val_acc = history['val_accuracy']
train_loss = history['loss']
val_loss = history['val_loss']

epochs = range(1, len(train_acc) + 1)

# Accuracy Graph
plt.figure()
plt.plot(epochs, train_acc)
plt.plot(epochs, val_acc)
plt.xlabel("Epochs")
plt.ylabel("Accuracy")
plt.title("Epoch vs Accuracy - MobileNetV2")
plt.legend(["Training Accuracy", "Validation Accuracy"])
plt.show()

# Loss Graph
plt.figure()
plt.plot(epochs, train_loss)
plt.plot(epochs, val_loss)
plt.xlabel("Epochs")
plt.ylabel("Loss")
plt.title("Epoch vs Loss - MobileNetV2")
plt.legend(["Training Loss", "Validation Loss"])
plt.show()