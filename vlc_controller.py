
import cv2
import mediapipe as mp
import vlc
import os
import tkinter as tk
from tkinter import filedialog
from collections import deque, Counter

# VLC setup
VLC_PATH = r"C:\Program Files\VideoLAN\VLC"
os.add_dll_directory(VLC_PATH)

instance = vlc.Instance()
player = instance.media_player_new()

# Select video
root = tk.Tk()
root.withdraw()

video_path = filedialog.askopenfilename(
    title="Select a video",
    filetypes=[("Video files", "*.mp4 *.mkv *.avi *.mov")]
)

root.destroy()

if not video_path:
    print("No video selected.")
    raise SystemExit

media = instance.media_new(video_path)
player.set_media(media)
player.play()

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
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
history = deque(maxlen=9)
last_command = None

def recognize_fingers(hand):
    count = 0

    wrist = hand[0]
    thumb_tip = hand[4]
    thumb_mcp = hand[2]

    if (
        abs(thumb_tip.x - wrist.x) >
        abs(thumb_mcp.x - wrist.x) + 0.035
    ):
        count += 1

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
def perform_action(count):
    if count == 0:
        return "NO ACTION"

    elif count == 1:
        player.pause()
        return "PLAY / PAUSE"

    elif count == 2:
        position = player.get_time()
        if position >= 0:
            player.set_time(position + 10000)
        return "FORWARD 10 SECONDS"

    elif count == 3:
        position = player.get_time()
        if position >= 0:
            player.set_time(max(0, position - 10000))
        return "REWIND 10 SECONDS"

    elif count == 4:
        player.set_fullscreen(True)
        return "FULL SCREEN"

    elif count == 5:
        player.set_fullscreen(False)
        return "EXIT FULL SCREEN"

       


try:
    while True:
        success, frame = cap.read()

        if not success:
            print("Camera error")
            break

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

                if label != "Right":
                    continue

                count = recognize_fingers(hand)
                history.append(count)

                stable_count = Counter(history).most_common(1)[0][0]

                if len(history) == 9 and stable_count != last_command:
                    action = perform_action(stable_count)
                    last_command = stable_count
                    print("Gesture:", stable_count, "| Action:", action)

                text = f"Fingers: {count}"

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
            last_command = None

        cv2.imshow("Project Gesture - VLC Controller", display_frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:
    cap.release()
    landmarker.close()
    player.stop()
    instance.release()
    cv2.destroyAllWindows()
