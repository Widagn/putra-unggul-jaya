# Sistem Monitoring Progress Proyek Konstruksi dan Interior
## CV Putra Unggul Jaya

---

## Struktur Folder Proyek

```
putra_unggul_jaya/
├── manage.py
├── requirements.txt
├── .env                          ← konfigurasi environment (buat dari .env.example)
├── .env.example
├── test_settings.py              ← settings SQLite untuk testing
│
├── putra_unggul_jaya/            ← folder konfigurasi Django
│   ├── __init__.py
│   ├── settings.py               ← konfigurasi utama
│   ├── urls.py                   ← URL root
│   └── wsgi.py
│
├── konstruksi/                   ← aplikasi utama
│   ├── __init__.py
│   ├── admin.py                  ← registrasi Django Admin
│   ├── apps.py
│   ├── models.py                 ← model database
│   ├── views.py                  ← CBV: Dashboard, CRUD, Laporan, PDF
│   ├── forms.py                  ← form validasi
│   ├── urls.py                   ← URL routing
│   ├── migrations/               ← file migrasi database
│   ├── templatetags/             ← custom template tags
│   └── templates/
│       └── konstruksi/
│           ├── base.html         ← layout utama + sidebar
│           ├── login.html        ← halaman login
│           ├── dashboard.html    ← dashboard + Chart.js
│           ├── client_list.html
│           ├── client_detail.html
│           ├── client_form.html
│           ├── project_list.html
│           ├── project_detail.html  ← progress update + foto
│           ├── project_form.html
│           ├── laporan.html
│           └── confirm_delete.html
│
├── media/                        ← file upload (foto proyek)
│   └── project_photos/
├── static/                       ← file statis custom
└── static_root/                  ← collectstatic output
```

---

## Teknologi yang Digunakan

| Teknologi | Versi | Kegunaan |
|-----------|-------|----------|
| Python | 3.12 | Backend |
| Django | 5.0.6 | Web Framework |
| PostgreSQL | 14+ | Database Produksi |
| Bootstrap | 5.3.3 | UI Framework |
| Chart.js | 4.4.3 | Visualisasi Grafik |
| Bootstrap Icons | 1.11.3 | Ikon |
| ReportLab | 4.2.2 | Export PDF |
| Pillow | 10.3.0 | Upload & Proses Foto |
| django-crispy-forms | 2.1 | Form Bootstrap |
| python-decouple | 3.8 | Environment Config |
| whitenoise | 6.7.0 | Static Files |

---

## Langkah Instalasi (dari Awal)

### 1. Persiapan Sistem

```bash
# Pastikan Python 3.12 terinstal
python --version   # Python 3.12.x

# Pastikan pip tersedia
pip --version

# Pastikan PostgreSQL terinstal dan berjalan
# Ubuntu/Debian:
sudo apt install postgresql postgresql-contrib -y
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

### 2. Clone / Download Proyek

```bash
# Jika dari Git:
git clone <repository-url> putra_unggul_jaya
cd putra_unggul_jaya

# Atau ekstrak ZIP, lalu:
cd putra_unggul_jaya
```

### 3. Buat Virtual Environment

```bash
python -m venv venv

# Aktivasi (Linux/Mac):
source venv/bin/activate

# Aktivasi (Windows):
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Konfigurasi Database PostgreSQL

```bash
# Masuk ke PostgreSQL sebagai superuser
sudo -u postgres psql

# Buat database dan user
CREATE DATABASE putra_unggul_jaya_db;
CREATE USER puj_user WITH PASSWORD 'puj_password_aman';
GRANT ALL PRIVILEGES ON DATABASE putra_unggul_jaya_db TO puj_user;
ALTER USER puj_user CREATEDB;
\q
```

### 6. Konfigurasi Environment

```bash
# Salin file contoh
cp .env.example .env

# Edit file .env sesuai konfigurasi Anda
nano .env
```

Isi file `.env`:
```env
SECRET_KEY=ganti-dengan-secret-key-yang-aman-dan-panjang
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=putra_unggul_jaya_db
DB_USER=puj_user
DB_PASSWORD=puj_password_aman
DB_HOST=localhost
DB_PORT=5432
```

### 7. Buat Folder Media

```bash
mkdir -p media/project_photos
mkdir -p static_root
```

### 8. Jalankan Migrasi

```bash
python manage.py makemigrations
python manage.py migrate
```

### 9. Buat Superuser Admin

```bash
python manage.py createsuperuser
# Masukkan: username, email, password
```

### 10. Kumpulkan Static Files

```bash
python manage.py collectstatic --noinput
```

### 11. Jalankan Server

```bash
python manage.py runserver
```

Buka browser: **http://127.0.0.1:8000**

---

## Data Demo (Opsional)

Jalankan script berikut untuk membuat data demo:

```bash
python manage.py shell
```

Kemudian paste dan jalankan:

```python
from django.contrib.auth.models import User
from konstruksi.models import Client, Project, ProgressUpdate
from datetime import date, timedelta

# Admin user
User.objects.create_superuser('admin', 'admin@puj.com', 'admin123')

# Klien
c1 = Client.objects.create(
    nama='Budi Santoso', perusahaan='PT Maju Bersama',
    telepon='08123456789', alamat='Jl. Sudirman No. 10, Jakarta'
)
c2 = Client.objects.create(
    nama='Siti Rahayu', perusahaan='CV Karya Mandiri',
    telepon='08234567890', alamat='Jl. Gatot Subroto No. 5, Surabaya'
)

# Proyek
today = date.today()
p1 = Project.objects.create(
    kode_proyek='PUJ-2024-001', nama_proyek='Renovasi Kantor PT Maju Bersama',
    client=c1, kategori='interior', lokasi='Jakarta',
    tanggal_mulai=today-timedelta(30), deadline=today+timedelta(60),
    status='berjalan', progress=45
)
ProgressUpdate.objects.create(
    project=p1, tanggal=today, persentase=45,
    keterangan='Pengerjaan interior lantai 1 sedang berlangsung',
    updated_by='Mandor Joko'
)

exit()
```

---

## Fitur Aplikasi

### 🔐 1. Autentikasi
- Login / Logout dengan Django Authentication
- Session-based, redirect ke login jika belum login
- URL: `/login/`, `/logout/`

### 📊 2. Dashboard Statistik
- Total proyek, proyek berjalan, selesai, total klien
- Alert proyek yang melewati deadline
- **Grafik Doughnut**: distribusi status proyek (Chart.js)
- **Grafik Bar**: jumlah proyek per kategori (Chart.js)
- Tabel proyek terbaru
- Tabel proyek mendekati deadline + sisa hari
- Feed update progress terbaru
- URL: `/dashboard/`

### 👥 3. CRUD Data Klien
- List klien dengan pencarian & paginasi
- Detail klien + daftar proyek milik klien
- Tambah / Edit / Hapus klien
- URL: `/klien/`, `/klien/tambah/`, `/klien/<id>/`, `/klien/<id>/edit/`, `/klien/<id>/hapus/`

### 🏗️ 4. CRUD Data Proyek
- List proyek dengan filter (status, kategori, pencarian teks)
- Filter multi-parameter
- Badge status berwarna, progress bar visual
- Indikator overdue (melewati deadline)
- Tambah / Edit / Hapus proyek
- URL: `/proyek/`, `/proyek/tambah/`, `/proyek/<id>/`, dll.

### 📈 5. Update Progress Proyek
- Form update progress di halaman detail proyek
- Otomatis update status ke "Selesai" jika progress = 100%
- Riwayat semua update progress
- **Grafik Line**: timeline progress (Chart.js)
- **Gauge Chart**: progress keseluruhan (doughnut)
- Hapus update progress
- URL: `/proyek/<id>/progress/`

### 📸 6. Upload Dokumentasi Foto
- Upload foto dengan kategori (Sebelum / Proses / Sesudah / Masalah / Lainnya)
- Galeri foto dengan filter per kategori
- Preview foto modal (klik untuk perbesar)
- Hapus foto (termasuk file fisik)
- URL: `/proyek/<id>/foto/`

### 🔍 7. Monitoring Status Proyek
- Status: Belum Mulai / Sedang Berjalan / Selesai / Ditunda / Dibatalkan
- Kategori: Konstruksi / Maintenance AC / Maintenance Bangunan / Elektronik / ATK / Interior
- Deteksi otomatis proyek overdue
- Perhitungan sisa hari deadline

### 📄 8. Laporan & Export PDF
- Halaman laporan dengan filter status & kategori
- Statistik ringkasan (total, berjalan, selesai, avg progress)
- Export PDF landscape dengan ReportLab
- PDF berisi tabel lengkap semua proyek
- URL: `/laporan/`, `/laporan/export-pdf/`

---

## Struktur Database

### Tabel `konstruksi_client`
| Field | Tipe | Keterangan |
|-------|------|------------|
| id | BigAutoField | Primary Key |
| nama | CharField(200) | Nama klien |
| perusahaan | CharField(200) | Nama perusahaan |
| telepon | CharField(20) | Nomor telepon |
| email | EmailField | Email (opsional) |
| alamat | TextField | Alamat lengkap |
| created_at | DateTimeField | Waktu dibuat |

### Tabel `konstruksi_project`
| Field | Tipe | Keterangan |
|-------|------|------------|
| id | BigAutoField | Primary Key |
| kode_proyek | CharField(50) | Kode unik (PUJ-YYYY-NNN) |
| nama_proyek | CharField(300) | Nama proyek |
| client_id | ForeignKey | Relasi ke Client |
| kategori | CharField | Jenis proyek |
| lokasi | TextField | Lokasi proyek |
| deskripsi | TextField | Deskripsi (opsional) |
| nilai_kontrak | DecimalField | Nilai kontrak Rupiah |
| tanggal_mulai | DateField | Tanggal mulai |
| deadline | DateField | Target selesai |
| status | CharField | Status proyek |
| progress | IntegerField | Persentase (0-100) |
| created_at | DateTimeField | Waktu dibuat |
| updated_at | DateTimeField | Waktu diperbarui |

### Tabel `konstruksi_progressupdate`
| Field | Tipe | Keterangan |
|-------|------|------------|
| id | BigAutoField | Primary Key |
| project_id | ForeignKey | Relasi ke Project |
| tanggal | DateField | Tanggal update |
| keterangan | TextField | Catatan perkembangan |
| persentase | IntegerField | Persentase saat update |
| updated_by | CharField | Nama penanggung jawab |
| created_at | DateTimeField | Waktu dibuat |

### Tabel `konstruksi_projectphoto`
| Field | Tipe | Keterangan |
|-------|------|------------|
| id | BigAutoField | Primary Key |
| project_id | ForeignKey | Relasi ke Project |
| foto | ImageField | File foto |
| kategori | CharField | Kategori foto |
| keterangan | CharField | Keterangan foto |
| upload_date | DateTimeField | Waktu upload |

---

## URL Mapping Lengkap

| URL | View | Keterangan |
|-----|------|------------|
| `/` | CustomLoginView | Redirect ke login |
| `/login/` | CustomLoginView | Halaman login |
| `/logout/` | CustomLogoutView | Logout |
| `/dashboard/` | DashboardView | Dashboard utama |
| `/klien/` | ClientListView | Daftar klien |
| `/klien/tambah/` | ClientCreateView | Form tambah klien |
| `/klien/<id>/` | ClientDetailView | Detail klien |
| `/klien/<id>/edit/` | ClientUpdateView | Edit klien |
| `/klien/<id>/hapus/` | ClientDeleteView | Hapus klien |
| `/proyek/` | ProjectListView | Daftar proyek |
| `/proyek/tambah/` | ProjectCreateView | Form tambah proyek |
| `/proyek/<id>/` | ProjectDetailView | Detail + progress + foto |
| `/proyek/<id>/edit/` | ProjectUpdateView | Edit proyek |
| `/proyek/<id>/hapus/` | ProjectDeleteView | Hapus proyek |
| `/proyek/<id>/progress/` | ProgressUpdateCreateView | Update progress |
| `/progress/<id>/hapus/` | ProgressUpdateDeleteView | Hapus update |
| `/proyek/<id>/foto/` | ProjectPhotoUploadView | Upload foto |
| `/foto/<id>/hapus/` | ProjectPhotoDeleteView | Hapus foto |
| `/laporan/` | LaporanView | Halaman laporan |
| `/laporan/export-pdf/` | export_pdf | Download PDF |
| `/admin/` | Django Admin | Admin panel |

---

## Akun Default (setelah setup)

| Username | Password | Role |
|----------|----------|------|
| admin | (dibuat saat createsuperuser) | Superuser |

---

## Deployment Produksi

### Perubahan untuk Produksi:

1. **`.env`** — Set `DEBUG=False`, `SECRET_KEY` yang kuat
2. **`ALLOWED_HOSTS`** — Isi dengan domain/IP server
3. **Gunicorn** sebagai WSGI server:
   ```bash
   pip install gunicorn
   gunicorn putra_unggul_jaya.wsgi:application --bind 0.0.0.0:8000 --workers 3
   ```
4. **Nginx** sebagai reverse proxy untuk static & media files
5. **`collectstatic`** sebelum deploy:
   ```bash
   python manage.py collectstatic --noinput
   ```

---

## Troubleshooting

**Error: `psycopg2` tidak bisa diinstall**
```bash
sudo apt install libpq-dev python3-dev gcc -y
pip install psycopg2-binary
```

**Error: Database connection refused**
```bash
sudo systemctl start postgresql
# Cek konfigurasi .env (DB_HOST, DB_PORT, DB_USER, DB_PASSWORD)
```

**Error: No module named 'decouple'**
```bash
pip install python-decouple
```

**Static files tidak muncul**
```bash
python manage.py collectstatic --noinput
```

**Migration error**
```bash
python manage.py makemigrations konstruksi
python manage.py migrate
```
