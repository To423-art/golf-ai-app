import tempfile
import cv2
import numpy as np
import streamlit as st

st.set_page_config(page_title="Golf Swing Analyzer", layout="wide")

st.title("⛳️ 自分専用 AIゴルフスイング解析")
st.write("通常・スロー再生 ＆ 自由調整ライン付きコマ送り解析")

# サイドバー
st.sidebar.header("🎯 補助ラインの自由調整")
show_lines = st.sidebar.checkbox("補助ラインを表示する", value=True)
head_y = st.sidebar.slider("頭の高さ", 0.0, 1.0, 0.25)
axis_x = st.sidebar.slider("軸の位置（左右）", 0.0, 1.0, 0.55)
tilt_angle = st.sidebar.slider("前傾角度", -45, 45, 15)
hip_x = st.sidebar.slider("お尻の位置（左右）", 0.0, 1.0, 0.42)
hand_x = st.sidebar.slider("手元の左右位置", 0.0, 1.0, 0.48)
hand_y = st.sidebar.slider("手元の高さ位置", 0.0, 1.0, 0.60)

# アップロード注意書き
st.caption(
    "※200MBを超える動画はエラーになります。スマホで数秒にトリミングしてご使用ください。"
)
uploaded_file = st.file_uploader(
    "スイング動画を選択 (mp4, mov / 200MB以下)", type=["mp4", "mov"]
)

if uploaded_file is not None:
    tfile = tempfile.NamedTemporaryFile(delete=False)
    tfile.write(uploaded_file.read())

    cap = cv2.VideoCapture(tfile.name)
    frames = []

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        frames.append(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))

    cap.release()

    if len(frames) > 0:
        st.success(f"読み込み完了（全 {len(frames)} フレーム）")

        frame_idx = st.slider(
            "🎬 コマ送り（フレーム選択）", 0, len(frames) - 1, 0
        )
        img = frames[frame_idx].copy()
        h, w, _ = img.shape

        if show_lines:
            # 赤線（頭）
            hy = int(h * head_y)
            cv2.line(img, (0, hy), (w, hy), (255, 0, 0), 2)

            # 青線（軸）
            ax = int(w * axis_x)
            angle_rad = np.radians(tilt_angle)
            dx = int(np.sin(angle_rad) * h * 0.5)
            dy = int(np.cos(angle_rad) * h * 0.5)
            cv2.line(
                img,
                (ax - dx, hy - dy + int(h * 0.2)),
                (ax + dx, hy + dy + int(h * 0.2)),
                (0, 100, 255),
                2,
            )

            # 黄線（お尻）
            hx = int(w * hip_x)
            cv2.line(img, (hx, 0), (hx, h), (255, 255, 0), 2)

            # 緑枠（手元）
            hand_px = int(w * hand_x)
            hand_py = int(h * hand_y)
            box_w, box_h = int(w * 0.12), int(h * 0.12)
            cv2.rectangle(
                img,
                (hand_px - box_w // 2, hand_py - box_h // 2),
                (hand_px + box_w // 2, hand_py + box_h // 2),
                (0, 255, 0),
                2,
            )

        st.image(img, use_column_width=True)
