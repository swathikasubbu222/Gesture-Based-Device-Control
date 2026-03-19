import cv2
import glob
import mediapipe as mp

hands = mp.solutions.hands.Hands(static_image_mode=True, max_num_hands=1)

images = glob.glob(r"dataset/**/*.jpg", recursive=True)
print(f"Total images: {len(images)}")
found = 0
for img_path in images[:100]:  # Test first 100
    img = cv2.imread(img_path)
    if img is not None:
        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        res = hands.process(rgb)
        if res.multi_hand_landmarks:
            found += 1

print(f"Found hands in {found}/{min(len(images), 100)} cropped images")
