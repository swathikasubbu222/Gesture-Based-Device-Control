"""
train_model.py — Train an LSTM classifier on MobileNetV2 feature sequences.

Usage:
    python train_model.py

Input:
    processed_data/sequences.npy
    processed_data/seq_labels.npy

Output:
    models/gesture_model.h5
    models/label_map.json
"""

import os
import json
import numpy as np
from sklearn.model_selection import train_test_split
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout, Input, GaussianNoise
from tensorflow.keras.utils import to_categorical
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint
import config


def build_model(seq_len, feature_dim, num_classes):
    """Build LSTM model for gesture sequence classification."""
    model = Sequential([
        Input(shape=(seq_len, feature_dim)),
        GaussianNoise(0.1),  # Data augmentation for robust features
        LSTM(64, return_sequences=False),
        Dropout(0.5),
        Dense(32, activation="relu"),
        Dropout(0.5),
        Dense(num_classes, activation="softmax"),
    ])
    model.compile(
        optimizer="adam",
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model


def main():
    os.makedirs(config.MODEL_DIR, exist_ok=True)

    print("=" * 60)
    print("  MODEL TRAINING")
    print("=" * 60)

    # 1. Load data
    print("\n[STEP 1] Loading sequences...")
    sequences = np.load(os.path.join(config.PROCESSED_DIR, "sequences.npy"))
    seq_labels = np.load(os.path.join(config.PROCESSED_DIR, "seq_labels.npy"))
    print(f"  Sequences: {sequences.shape}")
    print(f"  Labels: {seq_labels.shape}, Classes: {len(np.unique(seq_labels))}")

    # 2. One-hot encode labels
    y = to_categorical(seq_labels, num_classes=config.NUM_CLASSES)

    # 3. Train / validation split
    X_train, X_val, y_train, y_val = train_test_split(
        sequences, y, test_size=0.2, random_state=42, stratify=seq_labels
    )
    print(f"  Train: {X_train.shape[0]}, Validation: {X_val.shape[0]}")

    # 4. Build model
    print("\n[STEP 2] Building LSTM model...")
    model = build_model(config.SEQ_LEN, config.FEATURE_DIM, config.NUM_CLASSES)
    model.summary()

    # 5. Callbacks
    callbacks = [
        EarlyStopping(monitor="val_loss", patience=5, restore_best_weights=True),
        ModelCheckpoint(config.MODEL_PATH, monitor="val_accuracy",
                        save_best_only=True, verbose=1),
    ]

    # 6. Train
    print("\n[STEP 3] Training...")
    history = model.fit(
        X_train, y_train,
        validation_data=(X_val, y_val),
        epochs=config.EPOCHS,
        batch_size=config.BATCH_SIZE,
        callbacks=callbacks,
        verbose=1,
    )

    # 7. Final evaluation
    loss, acc = model.evaluate(X_val, y_val, verbose=0)
    print(f"\n  Final val_loss: {loss:.4f}")
    print(f"  Final val_accuracy: {acc:.4f}")

    # 8. Save label map
    with open(config.LABEL_MAP_PATH, "w") as f:
        json.dump(config.INDEX_TO_LABEL, f, indent=2)
    print(f"\n[DONE] Model saved to {config.MODEL_PATH}")
    print(f"[DONE] Label map saved to {config.LABEL_MAP_PATH}")


if __name__ == "__main__":
    main()
