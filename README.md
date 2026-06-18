# 🦺 SafeGuard Vision

**Yapay Zeka Destekli İş Güvenliği Tespit Sistemi**  
*AI-Powered Workplace Safety Detection System*

---

## 🎯 Proje Hakkında

SafeGuard Vision, inşaat sahaları ve fabrikalarda çalışan işçilerin kişisel koruyucu ekipman (KKE) kullanımını yapay zeka ile gerçek zamanlı olarak denetleyen bir iş güvenliği sistemidir.

Sistem, güvenlik kameralarından gelen görüntüleri analiz ederek baretsiz veya yeleksiz çalışanları tespit eder, anlık uyarı verir ve ihlalleri otomatik olarak raporlar.

---

## 🚀 Özellikler

- 📷 **Görüntü Analizi** — Tek fotoğraf yükle, anında analiz et
- 🎥 **Video Analizi** — Video dosyası üzerinde frame frame tespit
- 🔴 **Canlı İzleme Paneli** — ISG uzmanı için gerçek zamanlı dashboard
- 📊 **İhlal Raporları** — Grafik ve CSV tabanlı ihlal takibi
- 📸 **Otomatik Ekran Görüntüsü** — İhlal anında otomatik kayıt
- 🌐 **Türkçe / İngilizce** dil desteği
- 🔗 **IP Kamera Entegrasyonu** — RTSP protokolü ile güvenlik kameralarına bağlanabilir

---

## 🛠️ Teknolojiler

| Teknoloji | Kullanım |
|---|---|
| Python 3.13 | Ana dil |
| Roboflow API | PPE tespit modeli (%96.9 mAP) |
| OpenCV | Görüntü işleme |
| Streamlit | Web arayüzü |
| Plotly | Grafikler |
| Pandas | Veri yönetimi |
| Typer + Rich | CLI arayüzü |

---

## ⚙️ Kurulum

```bash
# Repoyu klonla
git clone https://github.com/enesss2463/safeguard-vision.git
cd safeguard-vision

# Sanal ortam oluştur
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Paketleri yükle
pip install -r requirements.txt
```

---

## 🖥️ Kullanım

### Web Arayüzü (Streamlit)
```bash
streamlit run app/streamlit_app.py
```

### CLI
```bash
# Görüntü analizi
python cli/main.py image goruntu.jpg

# Video analizi
python cli/main.py video video.mp4

# İhlal loglarını listele
python cli/main.py logs
```

---

## 📁 Proje Yapısı
```
safeguard-vision/
├── core/
│   └── detector.py        # Tespit motoru + Roboflow API
├── app/
│   └── streamlit_app.py   # Web arayüzü
├── cli/
│   └── main.py            # Terminal arayüzü
├── data/
│   ├── logs/              # İhlal kayıtları (CSV)
│   └── screenshots/       # Otomatik kaydedilen ihlal görüntüleri
└── requirements.txt
```

## 🔍 Tespit Edilen İhlaller

- ⛑️ **Baret eksik** — Baretsiz kafa tespiti
- 🦺 **Yelek eksik** — Güvenlik yeleği tespiti *(geliştirme aşamasında)*

---

## 📡 Gerçek Kamera Entegrasyonu

Sistem mevcut IP güvenlik kameralarına RTSP protokolü ile entegre olabilir:

```python
# Güvenlik kamerası bağlantısı
cap = cv2.VideoCapture("rtsp://192.168.1.100:554/stream")
```

Herhangi bir donanım değişikliği gerektirmez.

---

## 👨‍💻 Geliştirici

**Enes** — Mersin Üniversitesi, Bilişim Sistemleri ve Teknolojileri

---

## 📄 Lisans

MIT License


---



# 🦺 SafeGuard Vision

**AI-Powered Workplace Safety Detection System**

---

## 🎯 About

SafeGuard Vision is a real-time workplace safety monitoring system that uses artificial intelligence to detect whether workers on construction sites and factories are wearing their personal protective equipment (PPE).

The system analyzes footage from security cameras, detects workers without helmets or safety vests, sends instant alerts, and automatically logs all violations.

---

## 🚀 Features

- 📷 **Image Analysis** — Upload a photo and analyze instantly
- 🎥 **Video Analysis** — Frame-by-frame detection on video files
- 🔴 **Live Monitoring Panel** — Real-time dashboard for safety officers
- 📊 **Violation Reports** — Chart and CSV-based violation tracking
- 📸 **Auto Screenshot** — Automatically saves violation frames
- 🌐 **Turkish / English** language support
- 🔗 **IP Camera Integration** — Connects to security cameras via RTSP protocol

---

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python 3.13 | Core language |
| Roboflow API | PPE detection model (96.9% mAP) |
| OpenCV | Image processing |
| Streamlit | Web interface |
| Plotly | Data visualization |
| Pandas | Data management |
| Typer + Rich | CLI interface |

---

## ⚙️ Installation

```bash
# Clone the repository
git clone https://github.com/enesss2463/safeguard-vision.git
cd safeguard-vision

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt
```

---

## 🖥️ Usage

### Web Interface (Streamlit)
```bash
streamlit run app/streamlit_app.py
```

### CLI
```bash
# Image analysis
python cli/main.py image image.jpg

# Video analysis
python cli/main.py video video.mp4

# List violation logs
python cli/main.py logs
```

---

## 🔍 Detected Violations

- ⛑️ **Helmet missing** — Detects workers without hard hats
- 🦺 **Vest missing** — Detects workers without safety vests *(in development)*

---

## 📡 Real Camera Integration

The system can integrate with existing IP security cameras via RTSP protocol:

```python
cap = cv2.VideoCapture("rtsp://192.168.1.100:554/stream")
```

No hardware changes required.

---

## 👨‍💻 Developer

**Enes** — Mersin University, Informatics Systems and Technologies

---

## 📄 License

MIT License