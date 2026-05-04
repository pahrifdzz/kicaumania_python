# 🐱 KICAW MANIA - Interactive Python Filter

Project ini adalah filter kamera interaktif berbasis Python menggunakan **OpenCV** dan **MediaPipe**. Program akan mendeteksi wajah dan tangan Anda secara *real-time*. Ketika jari Anda menyentuh hidung, 4 kucing "Kicaw Mania" akan muncul dan menari di layar!

## ✨ Fitur Utama
- **Face Landmark Detection:** Mendeteksi titik ujung hidung secara akurat.
- **Hand Tracking:** Melacak posisi jari tangan.
- **Real-time Video Overlay:** Menampilkan 4 video overlay di sudut layar.
- **Live Chroma Key (Green Screen Removal):** Menghilangkan *background* hijau pada video kucing dan menyatukannya dengan *webcam* secara langsung.

---

## ⚠️ Persyaratan Sistem (Sangat Penting!)
Untuk pengguna **Windows**, Anda **DIWAJIBKAN menggunakan Python 3.11**. 
Menggunakan Python 3.12 atau 3.13 akan menyebabkan *error* `ModuleNotFoundError: No module named 'mediapipe.python'` atau `has no attribute 'solutions'` karena *bug* kompatibilitas library bawaan Google.

---

## 🚀 Cara Instalasi

**1. Clone Repository**
Buka terminal Anda dan jalankan:
```bash
git clone [https://github.com/pahrifdzz/kicaumania_python.git](https://github.com/pahrifdzz/kicaumania_python.git)
cd kicaumania_python
```

**2. Buat Virtual Environment (Wajib Python 3.11)**
Pastikan Anda sudah menginstal Python 3.11 di sistem Anda, lalu jalankan:
```bash
py -3.11 -m venv env
```

**3. Aktifkan Virtual Environment**
Di Windows Command Prompt / PowerShell:
```bash
env\Scripts\activate
```
(Pastikan muncul tulisan (env) di sebelah kiri terminal Anda).

**4. Install Library yang Dibutuhkan**
Untuk menghindari error, sangat disarankan menggunakan versi MediaPipe yang paling stabil:
```bash
pip install opencv-python numpy mediapipe==0.10.9 protobuf==3.20.3
```

## 🎮 Cara Menjalankan Program
Setelah semua persiapan selesai, jalankan file utamanya dengan perintah:
```bash
python main.py
```
Cara Penggunaan:
- Berdirilah di depan kamera sampai garis deteksi tangan dan wajah muncul.
- Sentuh hidung Anda menggunakan jari (pastikan jari telunjuk terlihat oleh kamera).
- Voila! Kucing Kicaw Mania akan muncul!
- Tekan tombol Q pada keyboard untuk menutup program.

## 🛠️ Troubleshooting (Solusi Masalah)
**Kamera tidak menyala / layarnya hitam biru (Logo OBS):**
- Buka file main.py, cari baris cap = cv2.VideoCapture(1), lalu ubah angka 1 menjadi 0 atau 2 untuk menyesuaikan dengan index webcam bawaan laptop/komputer Anda.
**Video Kucing tidak muncul atau error:**
- Pastikan file kucing.mp4 berada di folder yang sama (sejajar) dengan file main.py.

