
import cv2
import mediapipe as mp

# Load the hand detection model
BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions

options = HandLandmarkerOptions(
    base_options=BaseOptions(
        model_asset_path="hand_landmarker.task"
    ),
    num_hands=2
)

landmarker = HandLandmarker.create_from_options(options)

# Start webcam
cap = cv2.VideoCapture(0)

print("Hand detection started!")

while True:
    success, frame = cap.read()

    if not success:
        print("Camera error!")
        break

    frame = cv2.flip(frame, 1)

    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    mp_image = mp.Image(
        image_format=mp.ImageFormat.SRGB,
        data=rgb_frame
    )

    result = landmarker.detect(mp_image)

    # Draw hand landmarks
    for hand in result.hand_landmarks:
        for point in hand:
            x = int(point.x * frame.shape[1])
            y = int(point.y * frame.shape[0])

            cv2.circle(frame, (x, y), 5, (0, 255, 0), -1)

    if result.hand_landmarks:
        cv2.putText(
            frame,
            "Hand Detected!",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 0),
            2
        )

    cv2.imshow("Project Gesture - Hand Detection", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
landmarker.close()
cv2.destroyAllWindows()
