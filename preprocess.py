"""
preprocess.py — Extract MobileNetV2 features from dataset images
              and create LSTM-ready sequences.

Usage:
    python preprocess.py

Outputs:
    processed_data/features.npy   — (N, 1280) feature vectors
    processed_data/labels.npy     — (N,) integer labels
    processed_data/sequences.npy  — (M, SEQ_LEN, 1280) sequences
    processed_data/seq_labels.npy — (M,) sequence labels
"""

import os
import numpy as np
import cv2
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input
from tensorflow.keras.models import Model
import config

# ─── Build feature extractor ─────────────────────────────────────────────────
print("[INFO] Loading MobileNetV2 feature extractor...")
base_model = MobileNetV2(
    weights="imagenet",
    include_top=False,
    input_shape=(config.IMG_SIZE, config.IMG_SIZE, 3),
    pooling="avg",
)
base_model.trainable = False
feature_extractor = Model(inputs=base_model.input, outputs=base_model.output)
print(f"[INFO] Feature extractor output shape: {feature_extractor.output_shape}")


def load_images_and_labels():
    """Load all images from dataset/ and return arrays + labels."""
    images = []
    labels = []

    for cls_name in config.GESTURE_CLASSES:
        cls_dir = os.path.join(config.DATASET_DIR, cls_name)
        if not os.path.isdir(cls_dir):
            print(f"[WARN] Skipping missing class directory: {cls_dir}")
            continue

        label_idx = config.LABEL_TO_INDEX[cls_name]
        files = sorted(os.listdir(cls_dir))
        print(f"  {cls_name}: {len(files)} images")

        for fname in files:
            fpath = os.path.join(cls_dir, fname)
            img = cv2.imread(fpath)
            if img is None:
                continue
            img = cv2.resize(img, (config.IMG_SIZE, config.IMG_SIZE))
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            images.append(img)
            labels.append(label_idx)

    return np.array(images, dtype=np.float32), np.array(labels, dtype=np.int32)


def extract_features(images):
    """Run images through MobileNetV2 to get 1280-d feature vectors."""
    preprocessed = preprocess_input(images.copy())
    features = feature_extractor.predict(preprocessed, batch_size=config.BATCH_SIZE, verbose=1)
    return features


def create_sequences(features, labels, seq_len):
    """
    Group features by class and create overlapping sequences of length seq_len.
    Each sequence gets the label of its constituent frames (must be same class).
    """
    sequences = []
    seq_labels = []

    # Group indices by label
    unique_labels = np.unique(labels)
    for lbl in unique_labels:
        idxs = np.where(labels == lbl)[0]
        class_features = features[idxs]

        if len(class_features) < seq_len:
            # Pad by repeating last frame
            padded = np.zeros((seq_len, features.shape[1]), dtype=np.float32)
            padded[: len(class_features)] = class_features
            padded[len(class_features) :] = class_features[-1]
            sequences.append(padded)
            seq_labels.append(lbl)
        else:
            # Sliding window with step = seq_len // 2 for overlapping sequences
            step = max(1, seq_len // 2)
            for start in range(0, len(class_features) - seq_len + 1, step):
                sequences.append(class_features[start : start + seq_len])
                seq_labels.append(lbl)

    return np.array(sequences, dtype=np.float32), np.array(seq_labels, dtype=np.int32)


def main():
    os.makedirs(config.PROCESSED_DIR, exist_ok=True)

    print("=" * 60)
    print("  PREPROCESSING PIPELINE")
    print("=" * 60)

    # 1. Load images
    print("\n[STEP 1] Loading images from dataset/...")
    images, labels = load_images_and_labels()
    print(f"  Total images: {len(images)}, Classes: {len(np.unique(labels))}")

    if len(images) == 0:
        print("[ERROR] No images found. Run collect_dataset.py first.")
        return

    # 2. Extract features
    print("\n[STEP 2] Extracting MobileNetV2 features...")
    features = extract_features(images)
    print(f"  Features shape: {features.shape}")

    np.save(os.path.join(config.PROCESSED_DIR, "features.npy"), features)
    np.save(os.path.join(config.PROCESSED_DIR, "labels.npy"), labels)

    # 3. Create sequences
    print(f"\n[STEP 3] Creating sequences (SEQ_LEN={config.SEQ_LEN})...")
    sequences, seq_labels = create_sequences(features, labels, config.SEQ_LEN)
    print(f"  Sequences shape: {sequences.shape}")
    print(f"  Sequence labels shape: {seq_labels.shape}")

    np.save(os.path.join(config.PROCESSED_DIR, "sequences.npy"), sequences)
    np.save(os.path.join(config.PROCESSED_DIR, "seq_labels.npy"), seq_labels)

    print("\n[DONE] Preprocessing complete. Files saved to processed_data/")


if __name__ == "__main__":
    main()
