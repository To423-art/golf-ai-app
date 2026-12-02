import os
import tempfile
import cv2
import numpy as np
import streamlit as st

st.set_page_config(page_title="Golf Swing Analyzer", layout="wide")

st.title("⛳️ 自分専用 AIゴルフスイング解析")
st.write("通常・スロー再生 ＆ 自由調整ライン付きコマ送り解析")

# サイドバー：ライン設定
st.sidebar.header("🎯 補助ラインの自由調整")
show_lines = st.sidebar.checkbox("補助ラインを表示する", value=True)

st.sidebar.subheader("🔴 頭の位置（赤線）")
head_y = st.sidebar.slider("頭の高さ", 0.0, 1.0, 0.25)

st.sidebar.subheader("🔵 スイング軸・前傾（青線）")
axis_x = st.sidebar.slider("軸の位置（左右）", 0.0, 1.0, 0.55)
tilt_angle = st.sidebar.slider("前傾角度", -45, 45, 15)

st.sidebar.subheader("🟡 お尻の壁（黄線）")
hip_x = st.sidebar.slider("お尻の位置（左右）", 0.0, 1.0, 0.42)

st.sidebar.subheader("🟢 手元の通り道（緑枠）")
hand_x = st.sidebar.slider("手元の左右位置", 0.0, 1.0, 0.48)
hand_y = st.sidebar.slider("手元の高さ位置", 0.0, 1.0, 0.60)

# 注意書き
st.caption(
    "※動画をアップロードして、スライダーでコマ送り解析ができます。"
)
uploaded_file = st.file_uploader(
    "スイング動画を選択 (mp4, mov)", type=["mp4", "mov"]
)

if uploaded_file is not None:
    # 一時ファイルとして動画を保存
    tfile = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
    tfile.write(uploaded_file.read())
    tfile.close()

    cap = cv2.VideoCapture(tfile.name)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    if total_frames > 0:
        st.success(f"動画の読み込み完了（全 {total_frames} フレーム）")

        # コマ送りスライダー
        frame_idx = st.slider(
            "🎬 コマ送り（フレーム選択）", 0, total_frames - 1, 0
        )

        # 必要なフレームだけをピンポイントで読み込む（メモリ負荷ゼロ）
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
        ret, frame = cap.read()

        if ret:
            img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w, _ = img.shape

            # 補助ライン描画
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

            st.image(
                img,
                caption=f"Frame {frame_idx + 1} / {total_frames}",
                use_column_width=True,
            )

    cap.release()
    # 一時ファイルの削除
    try:
        os.remove(tfile.name)
    except Exception:
        pass
