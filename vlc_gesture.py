
import cv2
import mediapipe as mp
from collections import deque, Counter

# MediaPipe setup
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

cap = cv2.VideoCapture(0)

# Store recent counts to reduce flickering
history = deque(maxlen=9)

def finger_angle(a, b, c):
    import math

    ba = (a.x - b.x, a.y - b.y)
    bc = (c.x - b.x, c.y - b.y)

    dot = ba[0] * bc[0] + ba[1] * bc[1]

    mag1 = math.hypot(*ba)
    mag2 = math.hypot(*bc)

    if mag1 == 0 or mag2 == 0:
        return 0

    value = dot / (mag1 * mag2)
    value = max(-1, min(1, value))

    return math.degrees(math.acos(value))


def recognize_fingers(hand):

    count = 0

    # Thumb: use distance from wrist to thumb tip
    wrist = hand[0]
    thumb_tip = hand[4]
    thumb_mcp = hand[2]

    if (
        abs(thumb_tip.x - wrist.x) >
        abs(thumb_mcp.x - wrist.x) + 0.035
    ):
        count += 1

    # Index, middle, ring and little fingers
    fingers = [
        (8, 6),
        (12, 10),
        (16, 14),
        (20, 18)
    ]

    for tip, joint in fingers:
        if hand[tip].y < hand[joint].y - 0.025:
            count += 1

    return count


while True:

    success, frame = cap.read()

    if not success:
        print("Camera error")
        break

    # Detect on original frame
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    mp_image = mp.Image(
        image_format=mp.ImageFormat.SRGB,
        data=rgb
    )

    result = landmarker.detect(mp_image)

    display_frame = cv2.flip(frame, 1)

    if result.hand_landmarks:

        for hand, handedness in zip(
            result.hand_landmarks,
            result.handedness
        ):

            label = handedness[0].category_name

            # MediaPipe handedness on original frame
            # Right hand is required
            if label != "Right":
                history.clear()
                continue

            count = recognize_fingers(hand)

            history.append(count)

            stable_count = Counter(history).most_common(1)[0][0]

            if stable_count == 5:
                text = "5 FINGERS - OPEN PALM"
            elif stable_count == 1:
                text = "1 FINGER"
            else:
                text = str(stable_count) + " FINGERS"

            cv2.putText(
                display_frame,
                text,
                (30, 60),
                cv2.FONT_HERSHEY_SIMPLEX,
                1.2,
                (0, 255, 0),
                3
            )

            for point in hand:
                x = int((1 - point.x) * display_frame.shape[1])
                y = int(point.y * display_frame.shape[0])

                cv2.circle(
                    display_frame,
                    (x, y),
                    5,
                    (0, 255, 0),
                    -1
                )

    else:
        history.clear()

    cv2.imshow(
        "Project Gesture - Finger Counting",
        display_frame
    )

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
landmarker.close()
cv2.destroyAllWindows()

