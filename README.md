# 🚩 Client Red Flag Detector

> **AI-powered tool untuk mendeteksi red flags dari calon klien/project**  
> Membantu freelancer & agency menghindari klien bermasalah sebelum deal!

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

---

## 📋 Daftar Isi

- [Latar Belakang](#-latar-belakang)
- [Fitur Utama](#-fitur-utama)
- [Demo & Screenshot](#-demo--screenshot)
- [Teknologi yang Digunakan](#-teknologi-yang-digunakan)
- [Cara Menjalankan di Lokal](#-cara-menjalankan-di-lokal)
- [Cara Mendapatkan API Key](#-cara-mendapatkan-api-key)
- [Struktur Project](#-struktur-project)
- [Link Deploy](#-link-deploy)

---

## 🎯 Latar Belakang

### Masalah

Freelancer dan agency sering mengalami masalah dengan klien seperti:
- **Payment issues** - klien tidak bayar, minta revisi terus tanpa bayar tambahan
- **Scope creep** - permintaan terus bertambah di luar kesepakatan awal
- **Unrealistic timeline** - deadline tidak masuk akal
- **Ghosting** - klien menghilang setelah project selesai
- **Disrespect** - meremehkan pekerjaan, tidak menghargai expertise

Masalah ini biasanya **baru disadari setelah project berjalan** atau bahkan setelah selesai, yang mengakibatkan kerugian waktu, tenaga, dan finansial.

### Solusi

**Client Red Flag Detector** menggunakan AI untuk menganalisis percakapan awal dengan calon klien dan mendeteksi tanda-tanda (red flags) klien bermasalah **SEBELUM** deal terjadi.

Dengan tool ini, freelancer dapat:
- Mendapatkan "second opinion" objektif tentang calon klien
- Mengidentifikasi potensi masalah lebih awal
- Menyiapkan strategi negosiasi yang tepat
- Memutuskan apakah akan lanjut atau menolak project

---

## ✨ Fitur Utama

### 1. 🔍 Deteksi 8 Kategori Red Flags

| Kategori | Contoh |
|----------|--------|
| 💰 Payment Risk | "Bayar setelah selesai ya", "Budget nego nanti" |
| 📋 Scope Creep | "Sekalian tambahin fitur X juga", "Yang penting bagus" |
| ⏰ Unrealistic Timeline | "Butuh 2 minggu untuk e-commerce lengkap" |
| 🎨 Revision Hell | "Revisi unlimited sampai puas" |
| 💬 Communication Issues | Respon lambat, tidak jelas, susah dihubungi |
| 🙄 Disrespect | "Kan tinggal bikin doang, gampang" |
| ⚖️ Contract Issues | "Gak usah pakai kontrak, trust-based aja" |
| 👻 Low Commitment | "Masih tanya-tanya dulu, belum pasti" |

### 2. 📊 Risk Scoring (0-100)

Setiap analisis menghasilkan skor risiko:
- **0-29**: 🟢 Low Risk - Klien terlihat profesional
- **30-59**: 🟡 Medium Risk - Ada beberapa hal yang perlu diklarifikasi
- **60-79**: 🟠 High Risk - Hati-hati, banyak red flags
- **80-100**: 🔴 Critical Risk - Pertimbangkan untuk menolak

### 3. ✅ Green Flags Detection

Tidak hanya red flags, tool ini juga mendeteksi tanda-tanda positif seperti:
- Klien responsive
- Budget dan timeline jelas
- Mau pakai kontrak
- Profesional dalam komunikasi

### 4. 💡 Actionable Recommendations

Setiap red flag dilengkapi dengan:
- Penjelasan mengapa ini masalah
- Quote/bukti dari percakapan
- Saran konkret untuk menghadapi

### 5. ✅ Pre-Deal Checklist

Checklist hal-hal yang harus dipastikan sebelum deal, disesuaikan dengan hasil analisis.

---

## 📸 Demo & Screenshot

### Tampilan Utama
![Main Interface](assets/screenshot_main.png)
*Interface input percakapan dan hasil analisis*

### Hasil Analisis High Risk
![High Risk Result](assets/screenshot_result.png)
*Contoh hasil analisis dengan risk score tinggi*

### Red Flags Detail
![Red Flags](assets/screenshot_redflags.png)
*Detail red flags dengan quotes dan saran*

---

## 🛠 Teknologi yang Digunakan

| Teknologi | Fungsi |
|-----------|--------|
| **Python 3.8+** | Bahasa pemrograman utama |
| **Streamlit** | Framework UI aplikasi web |
| **Groq API** | AI/LLM untuk analisis (Llama 3.3 70B) |
| **Requests** | HTTP client untuk API calls |

### Konsep Python yang Diterapkan

- ✅ **OOP (Object-Oriented Programming)**: Classes `RedFlagAnalyzer`, `UIComponents`, data classes
- ✅ **Data Classes & Dataclass**: `RedFlag`, `GreenFlag`, `AnalysisResult`
- ✅ **Enums**: `RiskLevel`, `RedFlagCategory`
- ✅ **Type Hints**: Semua function menggunakan type annotations
- ✅ **List Comprehension**: Untuk parsing data
- ✅ **Dictionary**: Mapping dan configuration
- ✅ **Exception Handling**: Try-except untuk error handling
- ✅ **Properties**: `@property` decorator untuk encapsulation

---

## 🚀 Cara Menjalankan di Lokal

### Prerequisites

- Python 3.8 atau lebih baru
- pip (Python package manager)
- Groq API Key (gratis)

### Langkah-langkah

1. **Clone atau download repository**
   ```bash
   git clone https://github.com/username/client-redflag-detector.git
   cd client-redflag-detector
   ```

2. **Buat virtual environment (opsional tapi disarankan)**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Jalankan aplikasi**
   ```bash
   streamlit run app.py
   ```

5. **Buka browser**
   
   Aplikasi akan otomatis terbuka di `http://localhost:8501`

6. **Masukkan Groq API Key**
   
   Masukkan API key di sidebar untuk mulai menggunakan

---

## 🔑 Cara Mendapatkan API Key

API key dari Groq **100% GRATIS** dengan limit yang sangat generous.

### Langkah-langkah:

1. Kunjungi [console.groq.com](https://console.groq.com)
2. Sign up dengan Google atau GitHub
3. Setelah login, klik **"API Keys"** di sidebar
4. Klik **"Create API Key"**
5. Copy API key yang muncul
6. Paste di aplikasi Client Red Flag Detector

### Batasan Free Tier:
- 30 requests per minute
- 14,400 requests per day
- Lebih dari cukup untuk penggunaan normal!

---

## 📁 Struktur Project

```
client_redflag_detector/
│
├── app.py              # Main Streamlit application
├── README.md           # Dokumentasi project (file ini)
├── requirements.txt    # Python dependencies
│
└── assets/             # (opsional) Screenshots dan gambar
    ├── screenshot_main.png
    ├── screenshot_result.png
    └── screenshot_redflags.png
```

### Penjelasan app.py:

| Section | Deskripsi |
|---------|-----------|
| `Config` | Konfigurasi aplikasi (API URL, thresholds) |
| `Enums` | RiskLevel, RedFlagCategory |
| `Data Classes` | RedFlag, GreenFlag, AnalysisResult |
| `RedFlagAnalyzer` | Class utama untuk analisis AI |
| `UIComponents` | Static methods untuk render UI |
| `SAMPLE_CONVERSATIONS` | Data contoh percakapan |
| `main()` | Entry point aplikasi |

---

## 🌐 Link Deploy

🔗 **Live Demo**: [https://client-redflag-detector.streamlit.app](https://client-redflag-detector.streamlit.app)

*(Ganti dengan link deploy aktual setelah di-deploy)*

---

## 📝 Contoh Penggunaan

### Input:
```
Klien: Halo, saya butuh website e-commerce lengkap. Budget nanti kita nego aja.
Freelancer: Baik, untuk e-commerce estimasi 15-25 juta dengan timeline 2-3 bulan.
Klien: Wah lama banget, saya butuhnya 2 minggu. Kan tinggal bikin doang.
Klien: Oh iya bayarnya setelah selesai dan saya puas ya. Revisi unlimited.
```

### Output:
```
📊 RISK SCORE: 78/100 (HIGH RISK)

🚩 RED FLAGS DETECTED:

1. 💰 Payment Risk - HIGH
   "bayarnya setelah selesai dan saya puas"
   → Saran: Minta DP minimal 50% sebelum mulai

2. ⏰ Unrealistic Timeline - HIGH
   "butuhnya 2 minggu" untuk e-commerce
   → Saran: Edukasi klien tentang timeline realistis

3. 🙄 Disrespect - MEDIUM
   "Kan tinggal bikin doang"
   → Saran: Jelaskan kompleksitas pekerjaan

4. 🎨 Revision Hell - HIGH
   "Revisi unlimited"
   → Saran: Batasi maksimal 3x revisi di kontrak
```

---

## 👨‍💻 Author

**[Nama Kamu]**
- GitHub: [@username](https://github.com/username)
- LinkedIn: [linkedin.com/in/username](https://linkedin.com/in/username)

---

## 📄 License

Project ini dilisensikan di bawah MIT License - lihat file [LICENSE](LICENSE) untuk detail.

---

## 🙏 Acknowledgments

- [Streamlit](https://streamlit.io/) - Framework UI yang luar biasa
- [Groq](https://groq.com/) - API AI yang cepat dan gratis
- [Llama 3.3](https://ai.meta.com/llama/) - Model AI dari Meta

---

<p align="center">
  Made with ❤️ untuk komunitas Freelancer Indonesia
</p>
