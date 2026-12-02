import base64
import os
import tempfile
import cv2
import numpy as np
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Golf Swing Analyzer", layout="wide", initial_sidebar_state="collapsed"
)

# 画面レイアウトの最適化CSS
st.markdown(
    """
<style>
    .block-container { padding-top: 0.5rem; padding-bottom: 0rem; max-width: 98%; }
    h1 { font-size: 1.3rem !important; margin-bottom: 0.2rem; }
    .stSlider { padding-top: 0rem; padding-bottom: 0rem; }
    div[data-testid="stImage"] img { max-height: 480px; width: auto !important; margin: 0 auto; object-fit: contain; }
</style>
""",
    unsafe_allow_html=True,
)

st.title("⛳️ AIゴルフスイング解析")

uploaded_file = st.file_uploader(
    "スイング動画を選択 (mp4, mov)", type=["mp4", "mov"], label_visibility="collapsed"
)

if uploaded_file is not None:
    video_bytes = uploaded_file.read()
    video_b64 = base64.b64encode(video_bytes).decode()

    tfile = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
    tfile.write(video_bytes)
    tfile.close()

    cap = cv2.VideoCapture(tfile.name)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    if total_frames > 0:
        # キーボード左右キー（← / →）対応JS
        components.html(
            """
            <script>
            const doc = window.parent.document;
            doc.addEventListener('keydown', function(e) {
                let sliders = doc.querySelectorAll('input[type="range"]');
                if (sliders.length > 0) {
                    let slider = sliders[0];
                    let val = parseInt(slider.value);
                    if (e.key === 'ArrowLeft') {
                        slider.value = Math.max(0, val - 1);
                        slider.dispatchEvent(new Event('input', { bubbles: true }));
                    } else if (e.key === 'ArrowRight') {
                        slider.value = Math.min(parseInt(slider.max), val + 1);
                        slider.dispatchEvent(new Event('input', { bubbles: true }));
                    }
                }
            });
            </script>
            """,
            height=0,
        )

        col1, col2 = st.columns([1.3, 1])

        with col2:
            st.markdown("### ⚙️ 再生モード ＆ 補助ライン")

            play_mode = st.radio(
                "モード選択",
                ["🎥 動画再生（再生/ストップ・速度変更）", "🎬 コマ送り解析（キーボード操作対応）"],
                horizontal=True,
            )

            if "動画再生" in play_mode:
                speed_val = st.select_slider(
                    "再生速度",
                    options=[0.25, 0.5, 1.0],
                    value=0.5,
                    format_func=lambda x: f"{x}x"
                )

            st.markdown("---")
            st.markdown("### 🎯 補助ライン調整")
            show_lines = st.checkbox("補助ラインを表示", value=True)

            c_a, c_b = st.columns(2)
            with c_a:
                head_y = st.slider("🔴 頭の高さ", 0.0, 1.0, 0.25)
                axis_x = st.slider("🔵 軸の位置", 0.0, 1.0, 0.55)
                tilt_angle = st.slider("前傾角度", -45, 45, 15)
            with c_b:
                hip_x = st.slider("🟡 お尻の位置", 0.0, 1.0, 0.42)
                hand_x = st.slider("🟢 手元左右", 0.0, 1.0, 0.48)
                hand_y = st.slider("手元高さ", 0.0, 1.0, 0.60)

        # SVGライン描画関数
        def draw_lines_opencv(frame_img):
            h, w, _ = frame_img.shape
            img_copy = frame_img.copy()
            if show_lines:
                hy = int(h * head_y)
                cv2.line(img_copy, (0, hy), (w, hy), (255, 0, 0), 2)

                ax = int(w * axis_x)
                angle_rad = np.radians(tilt_angle)
                dx = int(np.sin(angle_rad) * h * 0.5)
                dy = int(np.cos(angle_rad) * h * 0.5)
                cv2.line(
                    img_copy,
                    (ax - dx, hy - dy + int(h * 0.2)),
                    (ax + dx, hy + dy + int(h * 0.2)),
                    (0, 100, 255),
                    2,
                )

                hx = int(w * hip_x)
                cv2.line(img_copy, (hx, 0), (hx, h), (255, 255, 0), 2)

                hand_px = int(w * hand_x)
                hand_py = int(h * hand_y)
                box_w, box_h = int(w * 0.12), int(h * 0.12)
                cv2.rectangle(
                    img_copy,
                    (hand_px - box_w // 2, hand_py - box_h // 2),
                    (hand_px + box_w // 2, hand_py + box_h // 2),
                    (0, 255, 0),
                    2,
                )
            return img_copy

        with col1:
            if "動画再生" in play_mode:
                # SVGオーバーレイ付きの超軽量動画プレイヤー
                svg_lines = ""
                if show_lines:
                    hy_pct = head_y * 100
                    hx_pct = hip_x * 100
                    angle_rad = np.radians(tilt_angle)
                    dx_pct = np.sin(angle_rad) * 40
                    dy_pct = np.cos(angle_rad) * 40
                    ax_pct = axis_x * 100
                    ay_pct = hy_pct + 15
                    x1, y1 = ax_pct - dx_pct, ay_pct - dy_pct
                    x2, y2 = ax_pct + dx_pct, ay_pct + dy_pct
                    bx_pct = hand_x * 100 - 6
                    by_pct = hand_y * 100 - 6

                    svg_lines = f"""
                    <svg viewBox="0 0 100 100" preserveAspectRatio="none" style="position: absolute; top:0; left:0; width:100%; height:100%; pointer-events:none; z-index:10;">
                        <line x1="0" y1="{hy_pct}%" x2="100%" y2="{hy_pct}%" stroke="red" stroke-width="0.8" />
                        <line x1="{x1}%" y1="{y1}%" x2="{x2}%" y2="{y2}%" stroke="rgb(0,100,255)" stroke-width="0.8" />
                        <line x1="{hx_pct}%" y1="0" x2="{hx_pct}%" y2="100%" stroke="yellow" stroke-width="0.8" />
                        <rect x="{bx_pct}%" y="{by_pct}%" width="12%" height="12%" stroke="lime" stroke-width="0.8" fill="none" />
                    </svg>
                    """

                player_html = f"""
                <div style="position: relative; width: 100%; height: 480px; background: #000; border-radius: 8px; overflow: hidden; display: flex; justify-content: center; align-items: center;">
                    <video id="golf-video" controls autoplay loop style="max-width: 100%; max-height: 100%; object-fit: contain;">
                        <source src="data:video/mp4;base64,{video_b64}" type="video/mp4">
                    </video>
                    {svg_lines}
                </div>
                <script>
                    var vid = document.getElementById('golf-video');
                    if (vid) {{ vid.playbackRate = {speed_val}; }}
                </script>
                """
                components.html(player_html, height=490)

            else:
                # コマ送りモード
                frame_idx = st.slider(
                    "🎬 コマ送り（← → キー操作可）",
                    0,
                    total_frames - 1,
                    0,
                )

                cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
                ret, frame = cap.read()

                if ret:
                    img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    img_with_lines = draw_lines_opencv(img)

                    st.image(
                        img_with_lines,
                        caption=f"Frame {frame_idx + 1} / {total_frames}",
                        use_column_width=True,
                    )

    cap.release()
    try:
        os.remove(tfile.name)
    except Exception:
        pass
