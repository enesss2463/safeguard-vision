import streamlit as st
import cv2
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from PIL import Image
import sys
import os
import tempfile
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.detector import SafeGuardDetector

# ── SAYFA AYARLARI ─────────────────────────────────────────────
st.set_page_config(
    page_title="SafeGuard Vision",
    page_icon="🦺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── RENK PALETİ & CSS ──────────────────────────────────────────
st.markdown("""
<style>
    /* Ana arka plan */
    .stApp { background-color: #FFFFFF; }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #F5F5F5;
        border-right: 2px solid #FF7A00;
    }
    
    /* Başlık */
    .main-title {
        font-size: 2.4rem;
        font-weight: 800;
        color: #1A1A1A;
        letter-spacing: -1px;
    }
    .main-subtitle {
        font-size: 1rem;
        color: #555555;
        margin-top: -10px;
        margin-bottom: 20px;
    }
    .orange-bar {
        height: 4px;
        background: linear-gradient(90deg, #FF7A00, #FFB347);
        border-radius: 2px;
        margin-bottom: 24px;
    }
    
    /* Metrik kartları */
    .metric-card {
        background: #FFFFFF;
        border: 1.5px solid #E0E0E0;
        border-left: 4px solid #FF7A00;
        border-radius: 10px;
        padding: 16px 20px;
        margin-bottom: 12px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    }
    .metric-card h3 { color: #555555; font-size: 0.85rem; margin: 0; font-weight: 500; }
    .metric-card p  { color: #1A1A1A; font-size: 1.8rem; font-weight: 700; margin: 4px 0 0; }
    
    /* İhlal kutusu */
    .violation-box {
        background: #FFF3EC;
        border: 1.5px solid #FF7A00;
        border-left: 5px solid #E63946;
        border-radius: 8px;
        padding: 14px 18px;
        margin-bottom: 10px;
        color: #1A1A1A;
        font-weight: 600;
    }
    
    /* Güvenli kutu */
    .safe-box {
        background: #F0FFF4;
        border: 1.5px solid #00A550;
        border-radius: 8px;
        padding: 14px 18px;
        margin-bottom: 10px;
        color: #1A1A1A;
        font-weight: 600;
    }

    /* Butonlar */
    .stButton>button {
        background-color: #FF7A00;
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 8px 20px;
    }
    .stButton>button:hover { background-color: #E56A00; }

    /* Radio butonları */
    [data-testid="stSidebar"] label { color: #1A1A1A !important; font-weight: 500; }

    /* Tablo */
    .dataframe { border-radius: 8px; overflow: hidden; }

    /* Divider */
    hr { border-color: #F0F0F0; }
</style>
""", unsafe_allow_html=True)

# ── DİL DESTEĞİ ────────────────────────────────────────────────
LANG = {
    "tr": {
        "title": "SafeGuard Vision",
        "subtitle": "Yapay Zeka Destekli İş Güvenliği Tespit Sistemi",
        "settings": "⚙️ Ayarlar",
        "lang_label": "Dil / Language",
        "mode_label": "Mod Seç",
        "mode_image": "📷 Görüntü Analizi",
        "mode_video": "🎥 Video Analizi",
        "mode_report": "📊 İhlal Raporları",
        "upload_image": "Görüntü seç (JPG, PNG)",
        "upload_video": "Video seç (MP4, AVI)",
        "analyzing": "Analiz ediliyor...",
        "original": "Orijinal Görüntü",
        "result": "Tespit Sonucu",
        "violation": "⚠️ İHLAL TESPİT EDİLDİ",
        "safe": "✅ Tüm güvenlik ekipmanları mevcut!",
        "detections": "Tespit Edilen Nesneler",
        "object": "Nesne",
        "confidence": "Güven Skoru",
        "conf_bar": "Güven",
        "screenshot_saved": "📸 İhlal ekran görüntüsü kaydedildi",
        "total_violations": "Toplam İhlal",
        "violation_types": "İhlal Türü",
        "last_violation": "Son İhlal",
        "no_log": "Henüz ihlal kaydı yok.",
        "all_records": "Tüm Kayıtlar",
        "download_csv": "📥 CSV İndir",
        "frame": "Frame",
        "violation_count": "İhlal",
        "status": "Durum",
        "status_violation": "⚠️ İhlal",
        "status_safe": "✅ Güvenli",
        "completed": "Analiz tamamlandı! Toplam {} ihlal tespit edildi.",
        "chart_title": "İhlal Türlerine Göre Dağılım",
        "chart_time": "Zaman Bazlı İhlal Dağılımı",
        "helmet_missing": "Baret eksik",
        "persons_with_helmet": "Baretli kişi",
        "persons_without_helmet": "Baretsiz kişi",
        "mode_monitor": "🔴 Canlı İzleme",
        "monitor_title": "Canlı Güvenlik İzleme Paneli",
        "monitor_status_safe": "✅ SAHA GÜVENLİ",
        "monitor_status_danger": "🚨 İHLAL TESPİT EDİLDİ",
        "monitor_upload": "İzlenecek video dosyasını yükle",
        "monitor_start": "İzlemeyi Başlat",
        "monitor_total": "Toplam İhlal",
        "monitor_last": "Son İhlal Saati",
        "monitor_frame": "İşlenen Frame",
    },
    "en": {
        "title": "SafeGuard Vision",
        "subtitle": "AI-Powered Workplace Safety Detection System",
        "settings": "⚙️ Settings",
        "lang_label": "Dil / Language",
        "mode_label": "Select Mode",
        "mode_image": "📷 Image Analysis",
        "mode_video": "🎥 Video Analysis",
        "mode_report": "📊 Violation Reports",
        "upload_image": "Choose image (JPG, PNG)",
        "upload_video": "Choose video (MP4, AVI)",
        "analyzing": "Analyzing...",
        "original": "Original Image",
        "result": "Detection Result",
        "violation": "⚠️ VIOLATION DETECTED",
        "safe": "✅ All safety equipment present!",
        "detections": "Detected Objects",
        "object": "Object",
        "confidence": "Confidence Score",
        "conf_bar": "Confidence",
        "screenshot_saved": "📸 Violation screenshot saved",
        "total_violations": "Total Violations",
        "violation_types": "Violation Types",
        "last_violation": "Last Violation",
        "no_log": "No violation records yet.",
        "all_records": "All Records",
        "download_csv": "📥 Download CSV",
        "frame": "Frame",
        "violation_count": "Violations",
        "status": "Status",
        "status_violation": "⚠️ Violation",
        "status_safe": "✅ Safe",
        "completed": "Analysis complete! {} violations detected.",
        "chart_title": "Distribution by Violation Type",
        "chart_time": "Time-Based Violation Distribution",
        "helmet_missing": "Helmet missing",
        "persons_with_helmet": "With helmet",
        "persons_without_helmet": "Without helmet",
        "mode_monitor": "🔴 Live Monitor",
        "monitor_title": "Live Safety Monitoring Panel",
        "monitor_status_safe": "✅ SITE SECURE",
        "monitor_status_danger": "🚨 VIOLATION DETECTED",
        "monitor_upload": "Upload video file to monitor",
        "monitor_start": "Start Monitoring",
        "monitor_total": "Total Violations",
        "monitor_last": "Last Violation Time",
        "monitor_frame": "Processed Frames",
    }
}

# ── SIDEBAR ────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(f"<div style='font-size:1.4rem;font-weight:800;color:#1A1A1A;margin-bottom:4px;'>🦺 SafeGuard</div>", unsafe_allow_html=True)
    st.markdown("<div style='height:3px;background:linear-gradient(90deg,#FF7A00,#FFB347);border-radius:2px;margin-bottom:16px;'></div>", unsafe_allow_html=True)

    lang_choice = st.radio("🌐 Dil / Language", ["Türkçe", "English"], horizontal=True)
    L = LANG["tr"] if lang_choice == "Türkçe" else LANG["en"]

    st.markdown("---")
    mode = st.radio(L["mode_label"], [L["mode_image"], L["mode_video"], L["mode_monitor"], L["mode_report"]])

# ── BAŞLIK ─────────────────────────────────────────────────────
st.markdown(f"<div class='main-title'>🦺 {L['title']}</div>", unsafe_allow_html=True)
st.markdown(f"<div class='main-subtitle'>{L['subtitle']}</div>", unsafe_allow_html=True)
st.markdown("<div class='orange-bar'></div>", unsafe_allow_html=True)

# ── DETECTOR ───────────────────────────────────────────────────
@st.cache_resource
def load_detector():
    return SafeGuardDetector()

if mode != L["mode_report"]:  # raporlar API anahtarı gerektirmez
    try:
        detector = load_detector()
    except RuntimeError as e:
        st.error(str(e))
        st.stop()

def analyze(frame, frame_id=0):
    try:
        return detector.analyze_frame(frame, frame_id)
    except RuntimeError as e:
        st.error(str(e))
        st.stop()

os.makedirs("data/screenshots", exist_ok=True)

# ── GÖRÜNTÜ ANALİZİ ────────────────────────────────────────────
if mode == L["mode_image"]:
    uploaded = st.file_uploader(L["upload_image"], type=["jpg", "jpeg", "png"])

    if uploaded:
        uploaded.seek(0)
        file_bytes = np.asarray(bytearray(uploaded.read()), dtype=np.uint8)
        frame_bgr = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
        if frame_bgr is None:
            st.error("Görüntü okunamadı.")
            st.stop()
        image = Image.fromarray(cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB))

        col1, col2 = st.columns(2)
        with col1:
            st.image(image, caption=L["original"], use_container_width=True)

        with st.spinner(L["analyzing"]):
            annotated, detections, violations = analyze(frame_bgr)
            annotated_rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)

        with col2:
            st.image(annotated_rgb, caption=L["result"], use_container_width=True)

        st.markdown("---")

        # İhlal durumu
        if violations:
            for v in set(violations):
                st.markdown(f"<div class='violation-box'>⚠️ {L['violation']}: <b>{v}</b></div>", unsafe_allow_html=True)

            # Ekran görüntüsü kaydet
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            ss_path = f"data/screenshots/violation_{ts}.jpg"
            cv2.imwrite(ss_path, annotated)
            st.success(f"{L['screenshot_saved']}: `{ss_path}`")
        else:
            st.markdown(f"<div class='safe-box'>{L['safe']}</div>", unsafe_allow_html=True)

        # Tespit tablosu + güven skoru çubuğu
        if detections:
            st.subheader(L["detections"])
            for det in detections:
                label = det["label"]
                conf = det["confidence"]
                color = "#00A550" if label in ("helmet", "vest") else "#E63946"
                col_a, col_b, col_c = st.columns([2, 5, 1])
                with col_a:
                    st.markdown(f"<span style='color:{color};font-weight:600;'>{label}</span>", unsafe_allow_html=True)
                with col_b:
                    st.progress(conf)
                with col_c:
                    st.markdown(f"<span style='font-weight:700;color:#1A1A1A;'>{conf:.2f}</span>", unsafe_allow_html=True)

# ── VİDEO ANALİZİ ──────────────────────────────────────────────
elif mode == L["mode_video"]:
    uploaded_video = st.file_uploader(L["upload_video"], type=["mp4", "avi", "mov"])

    if uploaded_video:
        tfile = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
        tfile.write(uploaded_video.read())
        tfile.flush()

        cap = cv2.VideoCapture(tfile.name)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = cap.get(cv2.CAP_PROP_FPS)
        st.info(f"Video: {total_frames} frame | {fps:.1f} FPS")

        stframe = st.empty()
        progress = st.progress(0)
        violation_count = 0
        frame_id = 0
        first_violation_saved = False

        col1, col2, col3 = st.columns(3)
        metric_frames = col1.empty()
        metric_violations = col2.empty()
        metric_status = col3.empty()

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            annotated, _, violations = analyze(frame, frame_id)
            if violations:
                violation_count += 1
                if not first_violation_saved:
                    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                    cv2.imwrite(f"data/screenshots/video_violation_{ts}.jpg", annotated)
                    first_violation_saved = True

            annotated_rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)
            stframe.image(annotated_rgb, use_container_width=True)
            progress.progress(min(frame_id / max(total_frames, 1), 1.0))

            metric_frames.markdown(f"<div class='metric-card'><h3>{L['frame']}</h3><p>{frame_id}</p></div>", unsafe_allow_html=True)
            metric_violations.markdown(f"<div class='metric-card'><h3>{L['violation_count']}</h3><p style='color:#E63946;'>{violation_count}</p></div>", unsafe_allow_html=True)
            status_text = L["status_violation"] if violations else L["status_safe"]
            metric_status.markdown(f"<div class='metric-card'><h3>{L['status']}</h3><p>{status_text}</p></div>", unsafe_allow_html=True)

            frame_id += 1

        cap.release()
        st.success(L["completed"].format(violation_count))

# ── RAPORLAR ───────────────────────────────────────────────────
elif mode == L["mode_report"]:
    log_path = os.path.join("data", "logs", "violations.csv")

    if not os.path.exists(log_path):
        st.warning(L["no_log"])
    else:
        df = pd.read_csv(log_path)
        df["timestamp"] = pd.to_datetime(df["timestamp"])

        if lang_choice == "English":
            df["violation_type"] = df["violation_type"].replace({
                "Baret eksik": "Helmet missing",
                "Yelek eksik": "Vest missing",
            })

        # Metrik kartları
        col1, col2, col3 = st.columns(3)
        col1.markdown(f"<div class='metric-card'><h3>{L['total_violations']}</h3><p style='color:#E63946;'>{len(df)}</p></div>", unsafe_allow_html=True)
        col2.markdown(f"<div class='metric-card'><h3>{L['violation_types']}</h3><p>{df['violation_type'].nunique()}</p></div>", unsafe_allow_html=True)
        last = df["timestamp"].max()
        col3.markdown(f"<div class='metric-card'><h3>{L['last_violation']}</h3><p>{last.strftime('%H:%M:%S') if pd.notna(last) else '-'}</p></div>", unsafe_allow_html=True)

        st.markdown("---")

        fig1 = px.pie(
            df, names="violation_type",
            title=L["chart_title"],
            color_discrete_sequence=["#FF7A00", "#E63946", "#1A1A1A", "#FFB347"]
        )
        fig1.update_layout(paper_bgcolor="#FFFFFF", font_color="#1A1A1A", title_font_size=16)
        st.plotly_chart(fig1, use_container_width=True)

        df_time = df.copy()
        df_time["saat"] = df_time["timestamp"].dt.floor("h")
        df_grouped = df_time.groupby(["saat", "violation_type"]).size().reset_index(name="count")

        fig2 = px.line(
            df_grouped, x="saat", y="count", color="violation_type",
            title=L["chart_time"],
            markers=True,
            color_discrete_sequence=["#FF7A00", "#E63946"]
        )
        fig2.update_layout(
            paper_bgcolor="#FFFFFF", plot_bgcolor="#FAFAFA",
            font_color="#1A1A1A", title_font_size=16,
            xaxis=dict(gridcolor="#F0F0F0"),
            yaxis=dict(gridcolor="#F0F0F0"),
        )
        st.plotly_chart(fig2, use_container_width=True)

        st.subheader(L["all_records"])
        st.dataframe(df, use_container_width=True)

        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button(L["download_csv"], csv, "violations.csv", "text/csv")
        
        # ── CANLI İZLEME PANELİ ────────────────────────────────────────
elif mode == L["mode_monitor"]:
    st.markdown(f"""
    <div style='background:#1A1A1A;border-radius:12px;padding:20px 28px;margin-bottom:20px;'>
        <span style='color:#FF7A00;font-size:1.1rem;font-weight:700;'>🔴 LIVE</span>
        <span style='color:#FFFFFF;font-size:1.1rem;font-weight:700;margin-left:10px;'>{L['monitor_title']}</span>
    </div>
    """, unsafe_allow_html=True)

    uploaded_monitor = st.file_uploader(L["monitor_upload"], type=["mp4", "avi", "mov"])

    if uploaded_monitor:
        tfile = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
        tfile.write(uploaded_monitor.read())
        tfile.flush()

        if st.button(f"▶ {L['monitor_start']}", use_container_width=True):

            cap = cv2.VideoCapture(tfile.name)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

            # Panel elemanları
            status_box = st.empty()
            video_col, info_col = st.columns([3, 1])

            with video_col:
                stframe = st.empty()

            with info_col:
                card_frame    = st.empty()
                card_total    = st.empty()
                card_last     = st.empty()

            log_box = st.empty()

            frame_id = 0
            total_violations = 0
            last_violation_time = "-"
            log_entries = []

            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break

                annotated, detections, violations = analyze(frame, frame_id)
                annotated_rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)

                # Video göster
                stframe.image(annotated_rgb, use_container_width=True)

                if violations:
                    total_violations += 1
                    last_violation_time = datetime.now().strftime("%H:%M:%S")

                    # İhlal anı ekran görüntüsü
                    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                    ss_path = f"data/screenshots/live_{ts}_frame{frame_id}.jpg"
                    cv2.imwrite(ss_path, annotated)

                    # Log girişi ekle
                    for v in set(violations):
                        log_entries.append(f"🕐 {last_violation_time} — {v}")

                    # Kırmızı durum kutusu
                    status_box.markdown(f"""
                    <div style='background:#E63946;border-radius:10px;padding:16px 24px;
                                text-align:center;animation:pulse 1s infinite;'>
                        <span style='color:white;font-size:1.4rem;font-weight:800;'>
                            🚨 {L['monitor_status_danger']}
                        </span>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    status_box.markdown(f"""
                    <div style='background:#00A550;border-radius:10px;padding:16px 24px;
                                text-align:center;'>
                        <span style='color:white;font-size:1.4rem;font-weight:800;'>
                            {L['monitor_status_safe']}
                        </span>
                    </div>
                    """, unsafe_allow_html=True)

                # Metrik kartları
                card_frame.markdown(f"""
                <div class='metric-card'>
                    <h3>{L['monitor_frame']}</h3>
                    <p>{frame_id}</p>
                </div>""", unsafe_allow_html=True)

                card_total.markdown(f"""
                <div class='metric-card'>
                    <h3>{L['monitor_total']}</h3>
                    <p style='color:#E63946;'>{total_violations}</p>
                </div>""", unsafe_allow_html=True)

                card_last.markdown(f"""
                <div class='metric-card'>
                    <h3>{L['monitor_last']}</h3>
                    <p style='font-size:1.1rem;'>{last_violation_time}</p>
                </div>""", unsafe_allow_html=True)

                # İhlal log akışı
                if log_entries:
                    log_html = "<div style='background:#FFF3EC;border:1.5px solid #FF7A00;border-radius:8px;padding:12px;max-height:200px;overflow-y:auto;'>"
                    log_html += "<b style='color:#1A1A1A;'>📋 İhlal Akışı</b><br><br>"
                    for entry in log_entries[-8:]:
                        log_html += f"<div style='color:#E63946;font-size:0.85rem;margin-bottom:4px;'>{entry}</div>"
                    log_html += "</div>"
                    log_box.markdown(log_html, unsafe_allow_html=True)

                frame_id += 1

            cap.release()
            st.success(L["completed"].format(total_violations))