import streamlit as st
import cv2
import tempfile
import numpy as np

st.set_page_config(page_title="Golf Swing Analyzer", layout="wide")

st.title("⛳️ 自分専用 AIゴルフスイング解析")
st.caption("通常・スロー再生 ＆ 自由調整ライン付きコマ送り解析")

# サイドバーでラインの位置を自由調整
st.sidebar.header("🎯 補助ラインの自由調整")

show_lines = st.sidebar.checkbox("補助ラインを表示する", value=True)

if show_lines:
    st.sidebar.subheader("🔴 頭の位置（赤線）")
    head_y = st.sidebar.slider("頭の高さ", 0.0, 1.0, 0.25, 0.01)
    
    st.sidebar.subheader("🔵 スイング軸・前傾（青線）")
    spine_x = st.sidebar.slider("軸の位置（左右）", 0.0, 1.0, 0.55, 0.01)
    spine_angle = st.sidebar.slider("前傾角度", -45, 45, 15, 1)
    
    st.sidebar.subheader("🟡 お尻の壁（黄線）")
    hip_x = st.sidebar.slider("お尻の位置（左右）", 0.0, 1.0, 0.42, 0.01)
    
    st.sidebar.subheader("🟢 手元の通り道（緑枠）")
    hand_x = st.sidebar.slider("手元の左右位置", 0.0, 1.0, 0.48, 0.01)
    hand_y = st.sidebar.slider("手元の高さ位置", 0.0, 1.0, 0.60, 0.01)

# 動画アップロード
uploaded_file = st.file_uploader("スイング動画をアップロード（mp4, mov）", type=["mp4", "mov"])

if uploaded_file is not None:
    tfile = tempfile.NamedTemporaryFile(delete=False)
    tfile.write(uploaded_file.read())
    
    tab1, tab2 = st.tabs(["▶️ 通常・スロー再生", "🔍 1コマずつコマ送り解析"])
    
    with tab1:
        st.subheader("📹 スイング動画プレイヤー")
        st.caption("※動画右下の「⋮」メニューから再生速度（0.5倍や0.25倍のスロー）を変更できます。")
        
        col_vid, col_blank = st.columns([2, 3])
        with col_vid:
            st.video(tfile.name)
        
    with tab2:
        cap = cv2.VideoCapture(tfile.name)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = cap.get(cv2.CAP_PROP_FPS)
        
        st.success(f"動画全データ：{total_frames} フレーム（{int(fps)} fps）")
        
        frame_no = st.slider("解析したいコマ（フレーム）を選択（左右矢印キーで1コマずつ調整可能）", 1, total_frames, 1)
        
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_no - 1)
        ret, frame = cap.read()
        
        if ret:
            h, w, _ = frame.shape
            
            # ライン描画処理
            if show_lines:
                # 1. 頭の高さライン（赤）
                hy_px = int(h * head_y)
                cv2.line(frame, (0, hy_px), (w, hy_px), (0, 0, 255), 2)
                
                # 2. お尻の壁ライン（黄）
                hx_px = int(w * hip_x)
                cv2.line(frame, (hx_px, 0), (hx_px, h), (0, 255, 255), 2)
                
                # 3. スイング軸・前傾角度（青）
                sx_px = int(w * spine_x)
                rad = np.radians(spine_angle)
                dx = int(np.sin(rad) * h * 0.4)
                dy = int(np.cos(rad) * h * 0.4)
                cv2.line(frame, (sx_px - dx, int(h*0.3) - dy), (sx_px + dx, int(h*0.3) + dy), (255, 0, 0), 2)
                
                # 4. 手元の通り道ゾーン（緑）
                hdx_px = int(w * hand_x)
                hdy_px = int(h * hand_y)
                box_w, box_h = int(w * 0.12), int(h * 0.15)
                cv2.rectangle(frame, 
                              (hdx_px - box_w//2, hdy_px - box_h//2), 
                              (hdx_px + box_w//2, hdy_px + box_h//2), 
                              (0, 255, 0), 2)

            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            col1, col2 = st.columns([1, 2])
            
            with col1:
                st.image(frame_rgb, caption=f"コマ番号: {frame_no} / {total_frames}", width=380)
                
            with col2:
                st.subheader("💡 72 BPM ＆ 動作チェック")
                st.markdown("""
                * **72 BPMのリズム**: 切り返しで力まず脱力できているか
                * **左お尻の引き込み**: 黄色のラインにお尻を残したまま回転できているか
                * **胸の残し**: 開きが早すぎて引っ掛け・チーピンになっていないか
                * **手元の通り道**: 緑色の枠の中に手元が収まり、右腰が前に出ていないか
                """)
                st.markdown("---")
                st.subheader("✍️ このコマのメモ")
                st.text_area("インパクトやトップの気付きを記録", key=f"memo_{frame_no}", height=100)
                
        cap.release()