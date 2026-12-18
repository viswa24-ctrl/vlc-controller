
import os
import cv2
import vlc
import customtkinter as ctk

from tkinter import filedialog
from PIL import Image, ImageTk


# VLC configuration
VLC_DIR = r"C:\Program Files\VideoLAN\VLC"
VLC_DLL_HANDLE = os.add_dll_directory(VLC_DIR)

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class GesturePlayer(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("GESTURE PLAYER | Smart Media Control")
        self.geometry("1200x760")
        self.minsize(1000, 650)
        self.configure(fg_color="#0B1020")

        # VLC player
        self.instance = vlc.Instance()
        self.player = self.instance.media_player_new()

        # Webcam
        self.cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        self.camera_running = self.cap.isOpened()

        self.current_video = None
        self.camera_image = None

        self.create_interface()

        self.update_idletasks()
        self.player.set_hwnd(int(self.video_frame.winfo_id()))

        if self.camera_running:
            self.update_camera()
            self.set_status("CAMERA CONNECTED", "#42DDA0")
        else:
            self.set_status("CAMERA NOT DETECTED", "#FF6666")

        self.protocol("WM_DELETE_WINDOW", self.close_app)

    def create_interface(self):

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # SIDEBAR
        sidebar = ctk.CTkFrame(
            self, width=210, corner_radius=0,
            fg_color="#111A30"
        )
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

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
            ctk.CTkButton(
                sidebar, text=item, anchor="w",
                height=43, fg_color="#263F70" if item == "Dashboard"
                else "transparent",
                hover_color="#263F70"
            ).pack(fill="x", padx=15, pady=7)

        # MAIN AREA
        main = ctk.CTkFrame(self, fg_color="transparent")
        main.grid(row=0, column=1, sticky="nsew", padx=25, pady=22)

        main.grid_columnconfigure(0, weight=4)
        main.grid_columnconfigure(1, weight=2)
        main.grid_rowconfigure(1, weight=1)

        # HEADER
        header = ctk.CTkFrame(main, fg_color="transparent")
        header.grid(row=0, column=0, columnspan=2,
                    sticky="ew", pady=(0, 18))

        ctk.CTkLabel(
            header, text="Media Dashboard",
            font=("Arial", 27, "bold")
        ).pack(side="left")

        self.status = ctk.CTkLabel(
            header, text="SYSTEM READY",
            text_color="#42DDA0",
            font=("Arial", 12, "bold")
        )
        self.status.pack(side="right")

        # VIDEO PANEL
        video_panel = ctk.CTkFrame(
            main, fg_color="#111A30", corner_radius=18
        )
        video_panel.grid(row=1, column=0, sticky="nsew",
                         padx=(0, 12))

        video_panel.grid_columnconfigure(0, weight=1)
        video_panel.grid_rowconfigure(0, weight=1)

        self.video_frame = ctk.CTkFrame(
            video_panel, fg_color="#050812",
            corner_radius=12
        )
        self.video_frame.grid(
            row=0, column=0, sticky="nsew",
            padx=15, pady=15
        )

        # VIDEO CONTROLS
        controls = ctk.CTkFrame(
            video_panel, fg_color="transparent"
        )
        controls.grid(row=1, column=0, pady=(0, 15))

        self.make_button(controls, "OPEN VIDEO",
                         self.open_video, 0, 0)

        self.make_button(controls, "BACKWARD",
                         self.backward, 0, 1)

        self.make_button(controls, "PLAY / PAUSE",
                         self.play_pause, 0, 2)

        self.make_button(controls, "FORWARD",
                         self.forward, 0, 3)

        self.make_button(controls, "STOP",
                         self.stop_video, 0, 4)

        # CAMERA PANEL
        camera_panel = ctk.CTkFrame(
            main, fg_color="#111A30", corner_radius=18
        )
        camera_panel.grid(row=1, column=1, sticky="nsew")

        ctk.CTkLabel(
            camera_panel, text="LIVE CAMERA",
            font=("Arial", 17, "bold"),
            text_color="#65A8FF"
        ).pack(pady=(20, 10))

        self.camera_label = ctk.CTkLabel(
            camera_panel,
            text="Camera preview unavailable",
            text_color="#AAB7D0"
        )
        self.camera_label.pack(
            fill="both", expand=True, padx=12, pady=12
        )

        self.camera_status = ctk.CTkLabel(
            camera_panel,
            text="CAMERA CHECKING...",
            font=("Arial", 12, "bold")
        )
        self.camera_status.pack(pady=15)

        # BOTTOM STATUS
        ctk.CTkLabel(
            main,
            text="PROJECT GESTURE  |  VLC MEDIA CONTROL",
            text_color="#71809D",
            font=("Arial", 11)
        ).grid(row=2, column=0, columnspan=2, pady=15)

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

    # STATUS
    def set_status(self, message, color):
        self.status.configure(
            text=message, text_color=color
        )

    # OPEN VIDEO
    def open_video(self):

        path = filedialog.askopenfilename(
            filetypes=[
                ("Video files",
                 "*.mp4 *.avi *.mkv *.mov *.wmv"),
                ("All files", "*.*")
            ]
        )

        if path:
            self.current_video = path

            media = self.instance.media_new(path)
            self.player.set_media(media)
            self.player.play()

            self.set_status("VIDEO LOADED", "#42DDA0")

    # PLAY / PAUSE
    def play_pause(self):

        if self.current_video is None:
            self.set_status("OPEN A VIDEO FIRST", "#FFB347")
            return

        if self.player.is_playing():
            self.player.pause()
        else:
            self.player.play()

    # FORWARD 10 SECONDS
    def forward(self):

        if self.current_video:
            current = self.player.get_time()
            if current >= 0:
                self.player.set_time(current + 10000)

    # BACKWARD 10 SECONDS
    def backward(self):

        if self.current_video:
            current = self.player.get_time()
            if current >= 0:
                self.player.set_time(max(0, current - 10000))

    # STOP
    def stop_video(self):

        self.player.stop()
        self.set_status("VIDEO STOPPED", "#FFB347")

    # WEBCAM PREVIEW
    def update_camera(self):

        if not self.camera_running:
            return

        ret, frame = self.cap.read()

        if ret:
            frame = cv2.flip(frame, 1)
            frame = cv2.cvtColor(
                frame, cv2.COLOR_BGR2RGB
            )

            image = Image.fromarray(frame)
            image.thumbnail((320, 400))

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
                text="CAMERA FRAME ERROR",
                text_color="#FF6666"
            )

        self.after(40, self.update_camera)

    # CLOSE APPLICATION
    def close_app(self):

        if self.cap.isOpened():
            self.cap.release()

        self.player.stop()
        self.player.release()
        self.instance.release()

        self.destroy()


if __name__ == "__main__":

    app = GesturePlayer()
    app.mainloop()
