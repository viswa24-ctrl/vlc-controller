
import os
import cv2
import vlc
import time
import queue
import threading
import mediapipe as mp
import customtkinter as ctk

from collections import deque, Counter
from tkinter import filedialog
from PIL import Image


# ---------------- CONFIGURATION ----------------

VLC_PATH = r"C:\Program Files\VideoLAN\VLC"
MODEL_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "hand_landmarker.task"
)

VLC_DLL_HANDLE = os.add_dll_directory(VLC_PATH)

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


# ---------------- MAIN APPLICATION ----------------

class GesturePlayer(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("GESTURE PLAYER | Smart Media Control")
        self.geometry("1200x760")
        self.minsize(1000, 650)
        self.configure(fg_color="#0B1020")

        # VLC
        self.instance = vlc.Instance()
        self.player = self.instance.media_player_new()
        self.video_loaded = False
        self.current_video_path = None
        self.media_library = []

        # Fullscreen video window
        self.fullscreen_window = None
        self.fullscreen_frame = None
        self.is_video_fullscreen = False

        # Camera and recognition
        self.cap = None
        self.landmarker = None
        self.camera_thread = None
        self.camera_running = False

        self.history = deque(maxlen=9)
        self.last_command = None

        self.events = queue.Queue()
        self.latest_frame = None
        self.frame_lock = threading.Lock()

        self.camera_status_text = "CAMERA STARTING"

        self.create_interface()

        self.after(300, self.attach_vlc)
        self.after(40, self.update_interface)
        self.after(200, self.process_events)

        self.protocol("WM_DELETE_WINDOW", self.close_app)
        self.bind("<Escape>", lambda event: self.toggle_fullscreen(False))

        self.start_camera()

    # ---------------- INTERFACE ----------------

    def create_interface(self):

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        sidebar = ctk.CTkFrame(
            self, width=210, corner_radius=0,
            fg_color="#111A30"
        )
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)
        self.sidebar = sidebar

        ctk.CTkLabel(
            sidebar, text="GESTURE",
            font=("Arial", 27, "bold"),
            text_color="#65A8FF"
        ).pack(pady=(35, 0))

        ctk.CTkLabel(
            sidebar, text="SMART PLAYER",
            font=("Arial", 12, "bold"),
            text_color="#AAB7D0"
        ).pack(pady=(2, 40))

        for item in ["Dashboard", "Gesture Controls",
                     "Media Library", "Settings"]:

            commands = {
                "Dashboard": self.show_dashboard,
                "Gesture Controls": self.show_gesture_help,
                "Media Library": self.show_media_library,
                "Settings": self.show_settings,
            }

            ctk.CTkButton(
                sidebar,
                text=item,
                anchor="w",
                height=43,
                fg_color="#263F70" if item == "Dashboard"
                else "transparent",
                hover_color="#263F70",
                command=commands[item]
            ).pack(fill="x", padx=15, pady=7)

        ctk.CTkLabel(
            sidebar,
            text="PROJECT GESTURE\nVERSION 2.0",
            text_color="#71809D"
        ).pack(side="bottom", pady=25)

        # MAIN AREA

        main = ctk.CTkFrame(
            self, fg_color="transparent"
        )
        main.grid(
            row=0, column=1,
            sticky="nsew", padx=25, pady=22
        )
        self.main = main

        main.grid_columnconfigure(0, weight=4)
        main.grid_columnconfigure(1, weight=2)
        main.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(
            main, fg_color="transparent"
        )
        header.grid(
            row=0, column=0,
            columnspan=2, sticky="ew", pady=(0, 18)
        )
        self.header = header

        ctk.CTkLabel(
            header,
            text="Media Dashboard",
            font=("Arial", 27, "bold")
        ).pack(side="left")

        self.status = ctk.CTkLabel(
            header,
            text="SYSTEM STARTING",
            text_color="#FFB347",
            font=("Arial", 12, "bold")
        )
        self.status.pack(side="right")

        # VIDEO PANEL

        video_panel = ctk.CTkFrame(
            main, fg_color="#111A30",
            corner_radius=18
        )
        video_panel.grid(
            row=1, column=0,
            sticky="nsew", padx=(0, 12)
        )
        self.video_panel = video_panel

        video_panel.grid_columnconfigure(0, weight=1)
        video_panel.grid_rowconfigure(0, weight=1)

        self.video_frame = ctk.CTkFrame(
            video_panel,
            fg_color="#050812",
            corner_radius=12
        )
        self.video_frame.grid(
            row=0, column=0,
            sticky="nsew", padx=15, pady=15
        )

        # VIDEO BUTTONS

        controls = ctk.CTkFrame(
            video_panel, fg_color="transparent"
        )
        controls.grid(row=1, column=0, pady=(0, 15))
        self.controls = controls

        self.make_button(
            controls, "OPEN VIDEO",
            self.open_video, 0, 0
        )

        self.make_button(
            controls, "BACKWARD",
            self.backward, 0, 1
        )

        self.make_button(
            controls, "PLAY / PAUSE",
            self.play_pause, 0, 2
        )

        self.make_button(
            controls, "FORWARD",
            self.forward, 0, 3
        )

        self.make_button(
            controls, "STOP",
            self.stop_video, 0, 4
        )

        # CAMERA PANEL

        camera_panel = ctk.CTkFrame(
            main, fg_color="#111A30",
            corner_radius=18
        )
        camera_panel.grid(
            row=1, column=1, sticky="nsew"
        )
        self.camera_panel = camera_panel

        ctk.CTkLabel(
            camera_panel,
            text="LIVE CAMERA",
            font=("Arial", 17, "bold"),
            text_color="#65A8FF"
        ).pack(pady=(15, 8))

        self.camera_label = ctk.CTkLabel(
            camera_panel,
            text="Starting camera...",
            text_color="#AAB7D0"
        )
        self.camera_label.pack(
            fill="both", expand=True, padx=10, pady=10
        )

        self.camera_status = ctk.CTkLabel(
            camera_panel,
            text="CAMERA CHECKING",
            font=("Arial", 12, "bold")
        )
        self.camera_status.pack(pady=8)

        self.gesture_label = ctk.CTkLabel(
            camera_panel,
            text="GESTURE: WAITING",
            font=("Arial", 14, "bold"),
            text_color="#65A8FF"
        )
        self.gesture_label.pack(pady=8)

        self.action_label = ctk.CTkLabel(
            camera_panel,
            text="ACTION: NONE",
            font=("Arial", 12),
            text_color="#42DDA0"
        )
        self.action_label.pack(pady=(0, 18))

        self.footer = ctk.CTkLabel(
            main,
            text="PROJECT GESTURE | VLC MEDIA CONTROL",
            text_color="#71809D",
            font=("Arial", 11)
        )
        self.footer.grid(
            row=2, column=0,
            columnspan=2, pady=15
        )

    # ---------------- SIDEBAR PAGES ----------------

    def show_dashboard(self):
        self.set_status("DASHBOARD")
        self.focus_force()

    def show_media_library(self):
        window = ctk.CTkToplevel(self)
        window.title("Media Library | Gesture Player")
        window.geometry("760x600")
        window.minsize(620, 480)
        window.configure(fg_color="#0B1020")
        window.transient(self)

        header = ctk.CTkFrame(window, fg_color="transparent")
        header.pack(fill="x", padx=26, pady=(24, 8))
        ctk.CTkLabel(
            header, text="MEDIA LIBRARY", font=("Arial", 25, "bold"),
            text_color="#65A8FF"
        ).pack(side="left")
        ctk.CTkButton(
            header, text="+ ADD VIDEOS", width=130,
            command=lambda: self.add_library_files(window)
        ).pack(side="right")

        ctk.CTkLabel(
            window,
            text="Add videos to your session library, then select one to play.",
            text_color="#AAB7D0", font=("Arial", 12)
        ).pack(anchor="w", padx=28, pady=(0, 14))

        self.library_list_frame = ctk.CTkScrollableFrame(
            window, fg_color="#111A30", corner_radius=14
        )
        self.library_list_frame.pack(
            fill="both", expand=True, padx=26, pady=(0, 18)
        )
        self.refresh_media_library()

        footer = ctk.CTkFrame(window, fg_color="transparent")
        footer.pack(fill="x", padx=26, pady=(0, 20))
        ctk.CTkLabel(
            footer, text="Library items are kept for this app session.",
            text_color="#71809D", font=("Arial", 11)
        ).pack(side="left")
        ctk.CTkButton(
            footer, text="CLOSE", width=100,
            command=window.destroy
        ).pack(side="right")

    def add_library_files(self, parent_window=None):
        paths = filedialog.askopenfilenames(
            parent=parent_window or self,
            title="Add videos to Media Library",
            filetypes=[
                ("Video files", "*.mp4 *.avi *.mkv *.mov *.wmv *.mpeg *.mpg"),
                ("All files", "*.*")
            ]
        )
        for path in paths:
            if path not in self.media_library:
                self.media_library.append(path)
        if parent_window is not None and parent_window.winfo_exists():
            self.refresh_media_library()
        if paths:
            self.set_status(f"ADDED {len(paths)} VIDEO(S)")

    def refresh_media_library(self):
        frame = getattr(self, "library_list_frame", None)
        if frame is None or not frame.winfo_exists():
            return
        for child in frame.winfo_children():
            child.destroy()

        if not self.media_library:
            ctk.CTkLabel(
                frame, text="Your media library is empty.",
                text_color="#AAB7D0", font=("Arial", 15)
            ).pack(pady=45)
            ctk.CTkLabel(
                frame, text="Click + ADD VIDEOS to choose video files.",
                text_color="#71809D", font=("Arial", 12)
            ).pack(pady=(0, 35))
            return

        for index, path in enumerate(self.media_library):
            card = ctk.CTkFrame(frame, fg_color="#172541", corner_radius=10)
            card.pack(fill="x", padx=8, pady=6)
            details = ctk.CTkFrame(card, fg_color="transparent")
            details.pack(side="left", fill="x", expand=True, padx=12, pady=10)
            ctk.CTkLabel(
                details, text=os.path.basename(path), anchor="w",
                font=("Arial", 13, "bold"), text_color="white"
            ).pack(fill="x")
            ctk.CTkLabel(
                details, text=path, anchor="w", text_color="#8FA1C0",
                font=("Arial", 10)
            ).pack(fill="x", pady=(3, 0))
            ctk.CTkButton(
                card, text="PLAY", width=72,
                command=lambda video=path: self.play_library_item(video)
            ).pack(side="right", padx=(4, 8), pady=10)
            ctk.CTkButton(
                card, text="REMOVE", width=76,
                fg_color="#713B4A", hover_color="#91495C",
                command=lambda video=path: self.remove_library_item(video)
            ).pack(side="right", padx=4, pady=10)

    def remove_library_item(self, path):
        if path in self.media_library:
            self.media_library.remove(path)
        self.refresh_media_library()

    def play_library_item(self, path):
        if not os.path.isfile(path):
            self.set_status("VIDEO FILE NOT FOUND", "#FF6666")
            return
        self.load_video(path)

    def show_settings(self):
        window = ctk.CTkToplevel(self)
        window.title("Settings | Gesture Player")
        window.geometry("560x480")
        window.minsize(500, 430)
        window.configure(fg_color="#0B1020")
        window.transient(self)

        ctk.CTkLabel(
            window, text="APPLICATION SETTINGS",
            font=("Arial", 24, "bold"), text_color="#65A8FF"
        ).pack(anchor="w", padx=28, pady=(26, 6))
        ctk.CTkLabel(
            window, text="Customize the appearance of Gesture Player.",
            font=("Arial", 12), text_color="#AAB7D0"
        ).pack(anchor="w", padx=29, pady=(0, 20))

        appearance_card = ctk.CTkFrame(window, fg_color="#172541", corner_radius=12)
        appearance_card.pack(fill="x", padx=26, pady=8)
        ctk.CTkLabel(
            appearance_card, text="Appearance mode",
            font=("Arial", 14, "bold")
        ).pack(side="left", padx=16, pady=18)
        appearance = ctk.CTkOptionMenu(
            appearance_card, values=["Dark", "Light", "System"],
            command=self.change_appearance
        )
        appearance.set(ctk.get_appearance_mode().title())
        appearance.pack(side="right", padx=16, pady=12)

        scale_card = ctk.CTkFrame(window, fg_color="#172541", corner_radius=12)
        scale_card.pack(fill="x", padx=26, pady=8)
        ctk.CTkLabel(
            scale_card, text="Interface size",
            font=("Arial", 14, "bold")
        ).pack(side="left", padx=16, pady=18)
        scale = ctk.CTkOptionMenu(
            scale_card, values=["80%", "90%", "100%", "110%", "120%"],
            command=self.change_ui_scale
        )
        scale.set("100%")
        scale.pack(side="right", padx=16, pady=12)

        info = ctk.CTkFrame(window, fg_color="#111A30", corner_radius=12)
        info.pack(fill="x", padx=26, pady=12)
        ctk.CTkLabel(
            info, text="SYSTEM INFORMATION", font=("Arial", 12, "bold"),
            text_color="#65A8FF"
        ).pack(anchor="w", padx=16, pady=(13, 5))
        ctk.CTkLabel(
            info, text="Gesture Player  •  Version 2.0\n"
                       "Gesture input: Right hand\n"
                       "Video engine: VLC Media Player",
            justify="left", text_color="#AAB7D0", font=("Arial", 11)
        ).pack(anchor="w", padx=16, pady=(0, 14))

        ctk.CTkButton(
            window, text="CLOSE SETTINGS", width=160,
            command=window.destroy
        ).pack(pady=14)

    def change_appearance(self, mode):
        ctk.set_appearance_mode(mode.lower())

    def change_ui_scale(self, value):
        ctk.set_widget_scaling(int(value.replace("%", "")) / 100)

    # ---------------- GESTURE HELP WINDOW ----------------

    def show_gesture_help(self):

        help_window = ctk.CTkToplevel(self)
        help_window.title("Gesture Controls Guide")
        help_window.geometry("650x620")
        help_window.minsize(560, 520)
        help_window.configure(fg_color="#0B1020")
        help_window.transient(self)

        ctk.CTkLabel(
            help_window,
            text="GESTURE CONTROL GUIDE",
            font=("Arial", 25, "bold"),
            text_color="#65A8FF"
        ).pack(pady=(25, 8))

        ctk.CTkLabel(
            help_window,
            text="Control your VLC player using your right hand",
            font=("Arial", 13),
            text_color="#AAB7D0"
        ).pack(pady=(0, 20))

        gestures = [
            ("0 FINGERS", "No action"),
            ("1 FINGER", "Play / Pause"),
            ("2 FINGERS", "Forward 10 seconds"),
            ("3 FINGERS", "Backward 10 seconds"),
            ("4 FINGERS", "Enter Full Screen"),
            ("5 FINGERS", "Exit Full Screen")
        ]

        for gesture, action in gestures:
            card = ctk.CTkFrame(
                help_window,
                fg_color="#172541",
                corner_radius=12
            )
            card.pack(fill="x", padx=30, pady=6)

            ctk.CTkLabel(
                card,
                text=gesture,
                font=("Arial", 15, "bold"),
                text_color="#65A8FF",
                width=150
            ).pack(side="left", padx=15, pady=15)

            ctk.CTkLabel(
                card,
                text=action,
                font=("Arial", 14),
                text_color="white"
            ).pack(side="left", padx=10)

        ctk.CTkLabel(
            help_window,
            text="Tips: Keep your right hand visible and well-lit.\n"
                 "Open a video before using playback gestures.",
            font=("Arial", 12),
            text_color="#42DDA0",
            justify="center"
        ).pack(pady=20)

        ctk.CTkButton(
            help_window,
            text="CLOSE GUIDE",
            width=160,
            height=40,
            corner_radius=10,
            fg_color="#263F70",
            hover_color="#3565A8",
            command=help_window.destroy
        ).pack(pady=5)

    def make_button(self, parent, text, command, row, column):

        ctk.CTkButton(
            parent,
            text=text,
            width=105,
            height=42,
            corner_radius=10,
            fg_color="#263F70",
            hover_color="#3565A8",
            command=command
        ).grid(row=row, column=column, padx=4)

    # ---------------- VLC ----------------

    def attach_vlc(self):

        self.update_idletasks()

        # VLC stays attached to this original video frame permanently.
        # Fullscreen only changes the Tkinter layout; the native VLC
        # video window is never reparented or recreated.
        self.video_frame_hwnd = int(self.video_frame.winfo_id())
        self.player.set_hwnd(self.video_frame_hwnd)

    def set_status(self, message, color="#42DDA0"):

        self.status.configure(
            text=message,
            text_color=color
        )

    def open_video(self):

        path = filedialog.askopenfilename(
            filetypes=[
                ("Video files", "*.mp4 *.avi *.mkv *.mov *.wmv *.mpeg *.mpg"),
                ("All files", "*.*")
            ]
        )

        if path:
            if path not in self.media_library:
                self.media_library.append(path)
            self.load_video(path)

    def load_video(self, path):
        media = self.instance.media_new(path)
        self.player.set_media(media)
        self.current_video_path = path
        self.video_loaded = True
        self.player.play()
        self.set_status("VIDEO LOADED")

    def play_pause(self):

        if not self.video_loaded:
            self.set_status("OPEN A VIDEO FIRST", "#FFB347")
            return

        if self.player.is_playing():
            self.player.pause()
        else:
            self.player.play()

    def forward(self):

        if self.video_loaded:
            position = self.player.get_time()

            if position >= 0:
                self.player.set_time(position + 10000)

    def backward(self):

        if self.video_loaded:
            position = self.player.get_time()

            if position >= 0:
                self.player.set_time(
                    max(0, position - 10000)
                )

    def stop_video(self):

        if self.video_loaded:
            self.player.stop()

    def toggle_fullscreen(self, enabled):

        if not self.video_loaded:
            self.set_status("OPEN A VIDEO FIRST", "#FFB347")
            return

        enabled = bool(enabled)

        # Ignore repeated commands from a continuously detected hand pose.
        if enabled == self.is_video_fullscreen:
            return

        try:
            if enabled:
                self.enter_video_fullscreen()
            else:
                self.exit_video_fullscreen()

        except Exception as error:
            self.set_status("FULLSCREEN ERROR", "#FF6666")
            print("Fullscreen error:", repr(error))

    def enter_video_fullscreen(self):
        """Expand the existing VLC frame without changing its native HWND."""
        if self.is_video_fullscreen:
            return

        self.update_idletasks()

        # Hide dashboard elements, but do not destroy or move the VLC frame.
        self.sidebar.grid_remove()
        self.header.grid_remove()
        self.camera_panel.grid_remove()
        self.footer.grid_remove()
        self.controls.grid_remove()

        # Let the main content occupy the entire root window.
        self.main.grid_configure(
            row=0, column=0, sticky="nsew", padx=0, pady=0
        )
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)

        self.main.grid_columnconfigure(0, weight=1)
        self.main.grid_columnconfigure(1, weight=0)
        self.main.grid_rowconfigure(0, weight=0)
        self.main.grid_rowconfigure(1, weight=1)
        self.main.grid_rowconfigure(2, weight=0)

        self.video_panel.grid_configure(
            row=1, column=0, columnspan=2,
            sticky="nsew", padx=0, pady=0
        )
        self.video_panel.configure(corner_radius=0)
        self.video_frame.grid_configure(padx=0, pady=0)
        self.video_frame.configure(corner_radius=0)

        self.attributes("-fullscreen", True)
        self.update_idletasks()

        self.is_video_fullscreen = True
        self.set_status("VIDEO FULLSCREEN")

    def exit_video_fullscreen(self):
        """Restore the dashboard layout while keeping VLC on its same frame."""
        if not self.is_video_fullscreen:
            return

        self.attributes("-fullscreen", False)

        # Restore the original dashboard grid and column proportions.
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)

        self.main.grid_configure(
            row=0, column=1, sticky="nsew", padx=25, pady=22
        )
        self.main.grid_columnconfigure(0, weight=4)
        self.main.grid_columnconfigure(1, weight=2)
        self.main.grid_rowconfigure(0, weight=0)
        self.main.grid_rowconfigure(1, weight=1)
        self.main.grid_rowconfigure(2, weight=0)

        self.video_panel.grid_configure(
            row=1, column=0, columnspan=1,
            sticky="nsew", padx=(0, 12), pady=0
        )
        self.video_panel.configure(corner_radius=18)
        self.video_frame.grid_configure(padx=15, pady=15)
        self.video_frame.configure(corner_radius=12)

        self.sidebar.grid()
        self.header.grid()
        self.camera_panel.grid()
        self.footer.grid()
        self.controls.grid()

        self.update_idletasks()
        self.is_video_fullscreen = False
        self.set_status("DASHBOARD")

    # ---------------- FINGER RECOGNITION ----------------

    def recognize_fingers(self, hand):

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

    # ---------------- GESTURE ACTIONS ----------------

    def perform_action(self, count):

        if count == 0:
            return "NO ACTION"

        elif count == 1:

            if self.video_loaded:
                if self.player.is_playing():
                    self.player.pause()
                else:
                    self.player.play()

            return "PLAY / PAUSE"

        elif count == 2:

            if self.video_loaded:
                position = self.player.get_time()

                if position >= 0:
                    self.player.set_time(position + 10000)

            return "FORWARD 10 SECONDS"

        elif count == 3:

            if self.video_loaded:
                position = self.player.get_time()

                if position >= 0:
                    self.player.set_time(
                        max(0, position - 10000)
                    )

            return "BACKWARD 10 SECONDS"

        elif count == 4:

            self.toggle_fullscreen(True)
            return "FULL SCREEN"

        elif count == 5:

            self.toggle_fullscreen(False)
            return "EXIT FULL SCREEN"

    # ---------------- CAMERA THREAD ----------------

    def start_camera(self):

        if not os.path.exists(MODEL_PATH):
            self.camera_status_text = "MODEL FILE NOT FOUND"
            return

        try:
            self.cap = cv2.VideoCapture(
                0, cv2.CAP_DSHOW
            )

            if not self.cap.isOpened():
                self.camera_status_text = "CAMERA NOT OPENED"
                return

            options = mp.tasks.vision.HandLandmarkerOptions(
                base_options=mp.tasks.BaseOptions(
                    model_asset_path=MODEL_PATH
                ),
                num_hands=2
            )

            self.landmarker = (
                mp.tasks.vision.HandLandmarker
                .create_from_options(options)
            )

            self.camera_running = True

            self.camera_thread = threading.Thread(
                target=self.camera_worker,
                daemon=True
            )
            self.camera_thread.start()

            self.camera_status_text = "CAMERA LIVE"

        except Exception as error:

            self.camera_status_text = "CAMERA ERROR"
            self.events.put(
                ("ERROR", str(error))
            )

    def camera_worker(self):

        while self.camera_running:

            success, frame = self.cap.read()

            if not success:
                self.events.put(
                    ("ERROR", "Unable to read webcam frame")
                )
                time.sleep(0.1)
                continue

            rgb = cv2.cvtColor(
                frame, cv2.COLOR_BGR2RGB
            )

            mp_image = mp.Image(
                image_format=mp.ImageFormat.SRGB,
                data=rgb
            )

            result = self.landmarker.detect(mp_image)

            display_frame = cv2.flip(frame, 1)

            if result.hand_landmarks:

                for hand, handedness in zip(
                    result.hand_landmarks,
                    result.handedness
                ):

                    label = handedness[0].category_name

                    if label != "Right":
                        continue

                    count = self.recognize_fingers(hand)

                    self.history.append(count)

                    stable_count = Counter(
                        self.history
                    ).most_common(1)[0][0]

                    if (
                        len(self.history) == 9
                        and stable_count != self.last_command
                    ):

                        self.last_command = stable_count

                        self.events.put(
                            ("GESTURE", stable_count)
                        )

                    cv2.putText(
                        display_frame,
                        f"Fingers: {count}",
                        (25, 50),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1,
                        (0, 255, 0),
                        2
                    )

                    for point in hand:

                        x = int(
                            (1 - point.x)
                            * display_frame.shape[1]
                        )
                        y = int(
                            point.y * display_frame.shape[0]
                        )

                        cv2.circle(
                            display_frame,
                            (x, y), 5,
                            (0, 255, 0), -1
                        )

                    break

            else:

                self.history.clear()
                self.last_command = None

            with self.frame_lock:
                self.latest_frame = cv2.cvtColor(
                    display_frame,
                    cv2.COLOR_BGR2RGB
                )

    # ---------------- UPDATE INTERFACE ----------------

    def update_interface(self):

        if not self.winfo_exists():
            return

        frame = None

        with self.frame_lock:
            if self.latest_frame is not None:
                frame = self.latest_frame.copy()

        if frame is not None:

            image = Image.fromarray(frame)
            image.thumbnail((350, 420))

            self.camera_image = ctk.CTkImage(
                light_image=image,
                dark_image=image,
                size=image.size
            )

            self.camera_label.configure(
                image=self.camera_image,
                text=""
            )

            self.camera_status.configure(
                text="● CAMERA LIVE",
                text_color="#42DDA0"
            )

        else:

            self.camera_status.configure(
                text=self.camera_status_text,
                text_color="#FFB347"
            )

        self.after(40, self.update_interface)

    def process_events(self):

        if not self.winfo_exists():
            return

        try:

            while True:

                event, value = self.events.get_nowait()

                if event == "GESTURE":

                    action = self.perform_action(value)

                    self.gesture_label.configure(
                        text=f"GESTURE: {value} FINGERS"
                    )

                    self.action_label.configure(
                        text=f"ACTION: {action}"
                    )

                elif event == "ERROR":

                    self.set_status(
                        "CAMERA ERROR",
                        "#FF6666"
                    )
                    print(value)

        except queue.Empty:
            pass

        self.after(200, self.process_events)

    # ---------------- CLOSE ----------------

    def close_app(self):

        self.camera_running = False

        if self.is_video_fullscreen:
            self.toggle_fullscreen(False)

        if self.cap is not None:
            self.cap.release()

        if self.landmarker is not None:
            self.landmarker.close()

        self.player.stop()
        self.player.release()
        self.instance.release()

        self.destroy()


if __name__ == "__main__":

    app = GesturePlayer()
    app.mainloop()
