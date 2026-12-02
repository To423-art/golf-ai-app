import tempfile
import cv2
import numpy as np
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Golf Swing Analyzer", layout="wide", initial_sidebar_state="collapsed"
)

st.title("⛳️ AIゴルフスイング解析")

uploaded_file = st.file_uploader(
    "スイング動画を選択 (mp4, mov)", type=["mp4", "mov"], label_visibility="collapsed"
)

if uploaded_file is not None:
    tfile = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
    tfile.write(uploaded_file.getvalue())
    tfile.close()

    cap = cv2.VideoCapture(tfile.name)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    if total_frames > 0:
        # コマ送り位置のセッション状態初期化
        if "frame_idx" not in st.session_state:
            st.session_state.frame_idx = 0

        col1, col2 = st.columns([1.3, 1])

        with col2:
            st.markdown("### ⚙️ 再生モード ＆ 補助ライン")
            play_mode = st.radio(
                "モード選択",
                ["🎬 コマ送り解析（詳細チェック）", "🎥 動画再生（スロー再生・一時停止）"],
                horizontal=True,
            )

            if "動画再生" in play_mode:
                speed_choice = st.selectbox(
                    "再生スピードを選択",
                    [0.5, 0.25, 1.0],
                    format_func=lambda x: f"{x}倍速（スロー）" if x < 1.0 else "1.0倍速（通常）",
                    index=0,
                )

            st.markdown("---")
            st.markdown("### 🎯 補助ライン調整")
            show_lines = st.checkbox("補助ラインを表示", value=True)

            c_a, c_b = st.columns(2)
            with c_a:
 head_y = st.slider("🔴 頭の高さ", 0.0, 1.0, 0.34)
 axis_x = st.slider("🔵 軸の位置", 0.0, 1.0, 0.19)
 tilt_angle = st.slider("前傾角度", -45, 45, -29)
            with c_b:
 hip_x = st.slider("🟡 お尻の位置", 0.0, 1.0, 0.12)
 hand_x = st.slider("🟢 手元左右", 0.0, 1.0, 0.37)
 hand_y = st.slider("手元高さ", 0.0, 1.0, 0.60)

        with col1:
            if "動画再生" in play_mode:
                st.video(tfile.name)
                
                # 動画プレイヤーの再生速度を自動セットする軽量スクリプト
                components.html(
                    f"""
                    <script>
                    const doc = window.parent.document;
                    const video = doc.querySelector('video');
                    if (video) {{
                        video.playbackRate = {speed_choice};
                    }}
                    </script>
                    """,
                    height=0,
                )
                st.caption(f"※選択中: {speed_choice}倍速（プレイヤー右下の「⋮」メニューからも自由に変更できます）")
            else:
                # コマ送り操作用ボタン列（スマホ用）
                b_col1, b_col2, b_col3, b_col4 = st.columns(4)
                with b_col1:
                    if st.button("⏪ 5コマ戻る", use_container_width=True):
                        st.session_state.frame_idx = max(0, st.session_state.frame_idx - 5)
                with b_col2:
                    if st.button("◀️ 1コマ戻る", use_container_width=True):
                        st.session_state.frame_idx = max(0, st.session_state.frame_idx - 1)
                with b_col3:
                    if st.button("1コマ進む ▶️", use_container_width=True):
                        st.session_state.frame_idx = min(total_frames - 1, st.session_state.frame_idx + 1)
                with b_col4:
                    if st.button("5コマ進む ⏩", use_container_width=True):
                        st.session_state.frame_idx = min(total_frames - 1, st.session_state.frame_idx + 5)

                # スライダー（キーボード操作 ＆ ボタン操作と全連動）
                frame_idx = st.slider(
                    "🎬 フレーム選択（キーボード ← → キー操作可）", 0, total_frames - 1, st.session_state.frame_idx
                )
                st.session_state.frame_idx = frame_idx

                # 確実にキーボード（← / →）を受け取るためのJSコードをスライダー直下に配置
                components.html(
                    """
                    <script>
                    const pDoc = window.parent.document;
                    pDoc.onkeydown = function(e) {
                        let sliders = pDoc.querySelectorAll('input[type="range"]');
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
                    };
                    </script>
                    """,
                    height=0,
                )

                cap.set(cv2.CAP_PROP_POS_FRAMES, st.session_state.frame_idx)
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
                        cv2.line(img, (ax - dx, hy - dy + int(h * 0.2)), (ax + dx, hy + dy + int(h * 0.2)), (0, 100, 255), 2)
                        # 黄線（お尻）
                        hx = int(w * hip_x)
                        cv2.line(img, (hx, 0), (hx, h), (255, 255, 0), 2)
                        # 緑枠（手元）
                        hand_px = int(w * hand_x)
                        hand_py = int(h * hand_y)
                        box_w, box_h = int(w * 0.12), int(h * 0.12)
                        cv2.rectangle(img, (hand_px - box_w // 2, hand_py - box_h // 2), (hand_px + box_w // 2, hand_py + box_h // 2), (0, 255, 0), 2)

                    st.image(img, caption=f"Frame {st.session_state.frame_idx + 1} / {total_frames}", use_column_width=True)

    cap.release()
