import os
import tempfile
import cv2
import numpy as np
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Golf Swing Analyzer", layout="wide", initial_sidebar_state="collapsed"
)

# カスタムCSS：スクロールを極力なくしコンパクトに収める
st.markdown(
    """
<style>
    .block-container { padding-top: 1rem; padding-bottom: 0rem; max-width: 95%; }
    h1 { font-size: 1.5rem !important; margin-bottom: 0rem; }
    .stSlider { padding-top: 0rem; padding-bottom: 0rem; }
    div[data-testid="stImage"] img { max-height: 480px; object-fit: contain; }
</style>
""",
    unsafe_allow_html=True,
)

st.title("⛳️ AIゴルフスイング解析")

uploaded_file = st.file_uploader(
    "スイング動画を選択 (mp4, mov)", type=["mp4", "mov"], label_visibility="collapsed"
)

if uploaded_file is not None:
    tfile = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
    tfile.write(uploaded_file.read())
    tfile.close()

    cap = cv2.VideoCapture(tfile.name)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    if total_frames > 0:
        # キーボード左右キー（← / →）でスライダーを動かすJS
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

        # 画面を2列に分割（左：動画とコマ送り / 右：補助ラインの調整コントロール）
        col1, col2 = st.columns([1.2, 1])

        with col2:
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

        with col1:
            frame_idx = st.slider(
                "🎬 コマ送り（← → キー操作可）", 0, total_frames - 1, 0
            )

            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
            ret, frame = cap.read()

            if ret:
                img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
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

                st.image(
                    img,
                    caption=f"Frame {frame_idx + 1} / {total_frames}",
                    use_column_width=True,
                )

    cap.release()
    try:
        os.remove(tfile.name)
    except Exception:
        pass
