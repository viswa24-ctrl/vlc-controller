
import streamlit as st

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Gesture-Controlled VLC Player",
    page_icon="🎮",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>
.stApp {
    background-color: #0B1020;
    color: #FFFFFF;
}

[data-testid="stSidebar"] {
    background-color: #111A30;
    border-right: 1px solid #263653;
}

[data-testid="stHeader"] {
    background-color: #0B1020;
}

h1, h2, h3, p, label {
    color: #FFFFFF !important;
}

.main-title {
    font-size: 34px;
    font-weight: 800;
    color: #65A8FF;
    margin-bottom: 5px;
}

.subtitle {
    color: #AAB8D0;
    font-size: 15px;
}

.card {
    background-color: #151F35;
    border: 1px solid #263653;
    border-radius: 14px;
    padding: 22px;
    margin-bottom: 12px;
}

.card-title {
    color: #91A7C9;
    font-size: 14px;
}

.card-value {
    color: #65A8FF;
    font-size: 23px;
    font-weight: bold;
    margin-top: 8px;
}

.gesture-card {
    background-color: #151F35;
    border: 1px solid #263653;
    border-radius: 12px;
    padding: 18px;
    text-align: center;
    min-height: 135px;
}

.gesture-icon {
    font-size: 32px;
}

.gesture-name {
    font-size: 17px;
    font-weight: bold;
    color: #65A8FF;
    margin-top: 8px;
}

.gesture-action {
    color: #B8C6DC;
    font-size: 13px;
}

.section-title {
    color: #65A8FF;
    font-size: 23px;
    font-weight: bold;
    margin-top: 20px;
}

div.stButton > button {
    background-color: #2475D0;
    color: white;
    border: none;
    border-radius: 8px;
    font-weight: bold;
    width: 100%;
}

div.stButton > button:hover {
    background-color: #398BEA;
    color: white;
}

hr {
    border-color: #263653;
}
</style>
""", unsafe_allow_html=True)


# ---------------- SIDEBAR ----------------

st.sidebar.markdown(
    "<h2 style='color:#65A8FF;'>🎮 GESTURE VLC</h2>",
    unsafe_allow_html=True
)

st.sidebar.markdown("---")

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Dashboard",
        "Gesture Controls",
        "Media Library",
        "Settings"
    ]
)

st.sidebar.markdown("---")

st.sidebar.markdown(
    "<p style='color:#91A7C9;'>GESTURE ENGINE</p>",
    unsafe_allow_html=True
)

st.sidebar.info("Local companion: Not connected")

st.sidebar.markdown(
    "<p style='color:#7185A5;font-size:12px;'>Gesture-Controlled VLC Player</p>",
    unsafe_allow_html=True
)


# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.markdown(
        "<div class='main-title'>Gesture-Controlled VLC Player</div>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<div class='subtitle'>Control your media player using hand gestures.</div>",
        unsafe_allow_html=True
    )

    st.markdown("<br>", unsafe_allow_html=True)

    # STATUS CARDS

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="card">
            <div class="card-title">📷 CAMERA STATUS</div>
            <div class="card-value">Offline</div>
            <div class="subtitle">Waiting for local connection</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="card">
            <div class="card-title">✋ GESTURE ENGINE</div>
            <div class="card-value">Standby</div>
            <div class="subtitle">Waiting for local connection</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="card">
            <div class="card-title">▶️ VLC PLAYER</div>
            <div class="card-value">Disconnected</div>
            <div class="subtitle">Waiting for local connection</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown(
        "<div class='section-title'>Camera Preview</div>",
        unsafe_allow_html=True
    )

    st.markdown("""
    <div class="card" style="text-align:center;padding:65px 20px;">
        <div style="font-size:55px;">📷</div>
        <h3>Camera Preview Unavailable</h3>
        <p style="color:#91A7C9;">
        Start the local companion application to enable webcam access.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        "<div class='section-title'>Player Controls</div>",
        unsafe_allow_html=True
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.button("▶ Play", disabled=True)

    with c2:
        st.button("⏸ Pause", disabled=True)

    with c3:
        st.button("⏪ Rewind", disabled=True)

    with c4:
        st.button("⏩ Forward", disabled=True)

    st.caption(
        "These controls will become active after the local companion is connected."
    )


# ---------------- GESTURE CONTROLS ----------------

elif page == "Gesture Controls":

    st.markdown(
        "<div class='main-title'>Gesture Controls</div>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<div class='subtitle'>Available hand gestures and their actions.</div>",
        unsafe_allow_html=True
    )

    st.markdown("<br>", unsafe_allow_html=True)

    gestures = [
        ("✊", "0 Fingers", "Stop Video"),
        ("☝️", "1 Finger", "Play / Pause"),
        ("✌️", "2 Fingers", "Forward 10 Seconds"),
        ("🤟", "3 Fingers", "Rewind 10 Seconds"),
        ("🖖", "4 Fingers", "Enter Fullscreen"),
        ("🖐️", "5 Fingers", "Exit Fullscreen")
    ]

    for start in range(0, len(gestures), 3):

        cols = st.columns(3)

        for col, gesture in zip(cols, gestures[start:start+3]):

            icon, name, action = gesture

            with col:
                st.markdown(f"""
                <div class="gesture-card">
                    <div class="gesture-icon">{icon}</div>
                    <div class="gesture-name">{name}</div>
                    <div class="gesture-action">{action}</div>
                </div>
                """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    st.info(
        "Gesture recognition currently runs locally on your laptop. "
        "The online dashboard does not access your laptop camera directly."
    )


# ---------------- MEDIA LIBRARY ----------------

elif page == "Media Library":

    st.markdown(
        "<div class='main-title'>Media Library</div>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<div class='subtitle'>Manage and access your video collection.</div>",
        unsafe_allow_html=True
    )

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("""
    <div class="card" style="text-align:center;padding:55px 20px;">
        <div style="font-size:55px;">🎬</div>
        <h3>No Media Connected</h3>
        <p style="color:#91A7C9;">
        Connect the local companion to access videos stored on your laptop.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.button("Open Media Library", disabled=True)

    st.caption(
        "Local video files will be handled by VLC on your laptop."
    )


# ---------------- SETTINGS ----------------

elif page == "Settings":

    st.markdown(
        "<div class='main-title'>Settings</div>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<div class='subtitle'>Application information and configuration.</div>",
        unsafe_allow_html=True
    )

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("### Application Information")

    st.markdown("""
    <div class="card">
        <p><b>Application:</b> Gesture-Controlled VLC Player</p>
        <p><b>Interface:</b> Streamlit Web Dashboard</p>
        <p><b>Gesture Recognition:</b> MediaPipe</p>
        <p><b>Video Player:</b> VLC Media Player</p>
        <p><b>Computer Vision:</b> OpenCV</p>
        <p><b>Connection:</b> Not Connected</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Gesture Configuration")

    st.write("0 Fingers → Stop")
    st.write("1 Finger → Play / Pause")
    st.write("2 Fingers → Forward 10 Seconds")
    st.write("3 Fingers → Rewind 10 Seconds")
    st.write("4 Fingers → Enter Fullscreen")
    st.write("5 Fingers → Exit Fullscreen")

    st.warning(
        "The online dashboard and laptop companion still need to be connected."
    )


# ---------------- FOOTER ----------------

st.markdown("---")

st.markdown(
    "<p style='text-align:center;color:#7185A5;font-size:12px;'>"
    "Gesture-Controlled VLC Player | Powered by Python"
    "</p>",
    unsafe_allow_html=True
)
