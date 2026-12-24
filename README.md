#  SafeGuard Vision

**Yapay Zeka Destekli İş Güvenliği Tespit Sistemi**  
*AI-Powered Workplace Safety Detection System*

---

##  Proje Hakkında

SafeGuard Vision, inşaat sahaları ve fabrikalarda çalışan işçilerin kişisel koruyucu ekipman (KKE) kullanımını yapay zeka ile gerçek zamanlı olarak denetleyen bir iş güvenliği sistemidir.

Sistem, güvenlik kameralarından gelen görüntüleri analiz ederek baretsiz veya yeleksiz çalışanları tespit eder, anlık uyarı verir ve ihlalleri otomatik olarak raporlar.

---

##  Özellikler

-  **Görüntü Analizi** — Tek fotoğraf yükle, anında analiz et
-  **Video Analizi** — Video dosyası üzerinde frame frame tespit
-  **Canlı İzleme Paneli** — ISG uzmanı için gerçek zamanlı dashboard
-  **İhlal Raporları** — Grafik ve CSV tabanlı ihlal takibi
-  **Otomatik Ekran Görüntüsü** — İhlal anında otomatik kayıt
-  **Türkçe / İngilizce** dil desteği
-  **IP Kamera Entegrasyonu** — RTSP protokolü ile güvenlik kameralarına bağlanabilir

---

##  Teknolojiler

| Teknoloji | Kullanım |
|---|---|
| Python 3.13 | Ana dil |
| Roboflow API — [hard-hat-workers](https://universe.roboflow.com/joseph-nelson/hard-hat-workers) | Baret tespit modeli (%96.9 mAP) |
| Roboflow API — [construction-safety](https://universe.roboflow.com/roboflow-100/construction-safety-gsnvb) (Roboflow 100, CC BY 4.0) | Yelek tespit modeli (%88.2 mAP) |
| OpenCV | Görüntü işleme |
| Streamlit | Web arayüzü |
| Plotly | Grafikler |
| Pandas | Veri yönetimi |
| Typer + Rich | CLI arayüzü |

---

##  Kurulum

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

### Roboflow API anahtarı

Baret ve yelek modelleri Roboflow üzerinde çalışır; her görüntü veya video karesi hesabınızdan iki istek harcar. Uygulama anahtarı `ROBOFLOW_API_KEY` ortam değişkeninden okur; değişken yoksa analiz başlamaz. Anahtarınızı [Roboflow](https://app.roboflow.com) hesabınızın API ayarlarından alıp uygulamayı başlatacağınız terminalde tanımlayın:

```powershell
# Windows (PowerShell)
$env:ROBOFLOW_API_KEY = "anahtarınız"
```

```bash
# Linux / Mac
export ROBOFLOW_API_KEY="anahtarınız"
```

Bu tanım yalnızca açık olan terminalde geçerlidir. Uygulama `.env` dosyasını kendiliğinden okumaz. Anahtarı koda yazmayın ve repoya eklemeyin.

---

##  Kullanım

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

##  Proje Yapısı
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
├── tests/
│   └── test_detector.py   # Tespit motoru testleri
└── requirements.txt
```

##  Tespit Edilen İhlaller

-  **Baret eksik** — Baretsiz kafa tespiti
-  **Yelek eksik** — Güvenlik yeleği olmayan çalışan tespiti

---

##  Gerçek Kamera Entegrasyonu

Sistem mevcut IP güvenlik kameralarına RTSP protokolü ile entegre olabilir:

```python
# Güvenlik kamerası bağlantısı
cap = cv2.VideoCapture("rtsp://192.168.1.100:554/stream")
```

Herhangi bir donanım değişikliği gerektirmez.

---

##  Geliştirici

**Enes** — Mersin Üniversitesi, Bilişim Sistemleri ve Teknolojileri

---

##  Lisans

MIT License


---



#  SafeGuard Vision

**AI-Powered Workplace Safety Detection System**

---

##  About

SafeGuard Vision is a real-time workplace safety monitoring system that uses artificial intelligence to detect whether workers on construction sites and factories are wearing their personal protective equipment (PPE).

The system analyzes footage from security cameras, detects workers without helmets or safety vests, sends instant alerts, and automatically logs all violations.

---

##  Features

-  **Image Analysis** — Upload a photo and analyze instantly
-  **Video Analysis** — Frame-by-frame detection on video files
-  **Live Monitoring Panel** — Real-time dashboard for safety officers
-  **Violation Reports** — Chart and CSV-based violation tracking
-  **Auto Screenshot** — Automatically saves violation frames
-  **Turkish / English** language support
-  **IP Camera Integration** — Connects to security cameras via RTSP protocol

---

##  Tech Stack

| Technology | Purpose |
|---|---|
| Python 3.13 | Core language |
| Roboflow API — [hard-hat-workers](https://universe.roboflow.com/joseph-nelson/hard-hat-workers) | Helmet detection model (96.9% mAP) |
| Roboflow API — [construction-safety](https://universe.roboflow.com/roboflow-100/construction-safety-gsnvb) (Roboflow 100, CC BY 4.0) | Vest detection model (88.2% mAP) |
| OpenCV | Image processing |
| Streamlit | Web interface |
| Plotly | Data visualization |
| Pandas | Data management |
| Typer + Rich | CLI interface |

---

##  Installation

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

### Roboflow API key

The helmet and vest models run on Roboflow; each image or video frame uses two requests from your account. The app reads the key from the `ROBOFLOW_API_KEY` environment variable and will not start an analysis without it. Get your key from the API settings of your [Roboflow](https://app.roboflow.com) account and set it in the terminal you start the app from:

```powershell
# Windows (PowerShell)
$env:ROBOFLOW_API_KEY = "your-key"
```

```bash
# Linux / Mac
export ROBOFLOW_API_KEY="your-key"
```

This lasts only for the open terminal. The app does not load `.env` files by itself. Do not put the key in the code or commit it.

---

##  Usage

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

##  Detected Violations

-  **Helmet missing** — Detects workers without hard hats
-  **Vest missing** — Detects workers without safety vests

---

##  Real Camera Integration

The system can integrate with existing IP security cameras via RTSP protocol:

```python
cap = cv2.VideoCapture("rtsp://192.168.1.100:554/stream")
```

No hardware changes required.

---

##  Developer

**Enes** — Mersin University, Informatics Systems and Technologies

---

##  License

MIT License