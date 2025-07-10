# Tugas Besar UAS Grafika Komputer
## Pengembangan Aplikasi Grafika 2D dan 3D Interaktif Menggunakan PyOpenGL

### Instalasi
1. Install dependensi yang diperlukan:
```bash
pip install -r requirements.txt
```

### Modul A: Aplikasi Grafika 2D Interaktif (`modul_a_2d.py`)

#### Fitur Utama:
1. **Penggambaran Objek Dasar**
   - Titik (klik mouse)
   - Garis (klik 1 titik, langsung jadi garis dengan panjang 100px)
   - Persegi (klik 1 titik, langsung jadi persegi 80x80px)
   - Ellipse (klik 1 titik, langsung jadi ellipse dengan radius 50px)

2. **Kontrol Warna**
   - `R` - Pilih warna merah
   - `G` - Pilih warna hijau
   - `B` - Pilih warna biru
   - `W` - Pilih warna putih
   - **Note**: Pilih warna terlebih dahulu sebelum menggambar objek

3. **Mode Penggambaran**
   - `1` - Mode titik
   - `2` - Mode garis
   - `3` - Mode persegi
   - `4` - Mode ellipse
   - `5` - Mode window (membuat window untuk clipping)

4. **Transformasi Geometri & Kontrol Objek**
   - Klik objek untuk memilih objek (bukan TAB)
   - Arrow keys - Translasi objek terpilih
   - `Q`/`E` - Rotasi objek terpilih (berputar pada pusatnya)
   - `S`/`D` - Scaling objek terpilih
   - `SPACE` - Reset transformasi objek terpilih
   - `[`/`]` - Ubah ketebalan objek terpilih
   - `C` - Clear semua objek

5. **Windowing & Clipping**
   - Mode window (`5`) - Klik 2 titik untuk membuat window
   - Window dapat di-drag (klik dan geser area window) atau resize (mode resize, klik sudut window)
   - Objek di dalam window: warna biru
   - Objek di luar window: tidak digambar (clipping, untuk garis menggunakan Cohen-Sutherland)

6. **Interaksi Mouse**
   - Klik pada objek untuk memilih objek
   - Klik dan drag pada window untuk memindahkan window
   - Klik sudut window (mode resize) untuk mengubah ukuran window

#### Cara Menjalankan:
```bash
python modul_a_2d.py
```

---

### Modul B: Aplikasi Grafika 3D Interaktif (`modul_b_3d.py`)

#### Fitur Utama:
1. **Visualisasi Objek 3D**
   - `1` - Tampilkan kubus
   - `2` - Tampilkan piramida

2. **Transformasi Objek 3D**
   - Arrow keys - Rotasi objek (X/Y axis)

3. **Kontrol Kamera 3D**
   - `W`/`S` - Zoom in/out kamera (maju/mundur)
   - `A`/`D` - Geser kamera kiri/kanan
   - `Q`/`E` - Geser kamera atas/bawah
   - `+`/`-` - Kontrol FOV (Field of View)
   - `SPACE` - Reset kamera dan objek

4. **Shading & Pencahayaan**
   - Ambient, diffuse, dan specular light (Phong shading)
   - Material properties

5. **Kamera dan Perspektif**
   - `gluLookAt` untuk posisi kamera
   - `gluPerspective` untuk proyeksi perspektif

#### Cara Menjalankan:
```bash
python modul_b_3d.py
```

---

### Struktur File:
```
grafkom_uas/
├── requirements.txt      # Dependensi Python
├── modul_a_2d.py        # Aplikasi grafika 2D
├── modul_b_3d.py        # Aplikasi grafika 3D
└── README.md            # Dokumentasi ini
```

### Dependensi:
- PyOpenGL
- PyOpenGL_accelerate
- pygame

### Catatan:
- Pastikan OpenGL drivers terinstall di sistem
- Untuk Windows, mungkin perlu menginstall Visual C++ redistributables
- Jika ada error, coba update graphics drivers

### Implementasi Algoritma:
- **Cohen-Sutherland Clipping**: Untuk clipping garis pada window 2D
- **Phong Shading**: Untuk pencahayaan 3D dengan ambient, diffuse, dan specular
- **Transformasi Matriks**: Translasi, rotasi, dan scaling menggunakan OpenGL matrix stack
- **Ukuran Tetap**: Setiap objek memiliki ukuran yang telah ditentukan dan tidak dapat diubah oleh user

---

#### Kontrol Ringkas

**Modul A (2D):**
- Pilih objek: klik mouse
- Translasi: panah
- Rotasi: Q/E
- Scaling: S/D
- Ketebalan: [ dan ]
- Window: klik dua titik, drag, resize (mode)

**Modul B (3D):**
- Rotasi objek: panah
- Kamera: W/S/A/D/Q/E
- FOV: + dan -
- Reset: SPACE 