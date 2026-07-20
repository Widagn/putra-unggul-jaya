from django.db import models
from django.utils import timezone


class Client(models.Model):
    nama = models.CharField(max_length=200, verbose_name='Nama')
    perusahaan = models.CharField(max_length=200, verbose_name='Perusahaan')
    telepon = models.CharField(max_length=20, verbose_name='Telepon')
    email = models.EmailField(blank=True, null=True, verbose_name='Email')
    alamat = models.TextField(verbose_name='Alamat')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Klien'
        verbose_name_plural = 'Klien'
        ordering = ['nama']

    def __str__(self):
        return f"{self.nama} - {self.perusahaan}"

    def total_proyek(self):
        return self.project_set.count()


class Project(models.Model):
    KATEGORI_CHOICES = [
        ('konstruksi', 'Konstruksi'),
        ('maintenance_ac', 'Maintenance AC'),
        ('maintenance_bangunan', 'Maintenance Bangunan'),
        ('elektronik', 'Pengadaan Alat Elektronik'),
        ('atk', 'Alat Tulis Kantor'),
        ('interior', 'Interior'),
    ]

    STATUS_CHOICES = [
        ('belum_mulai', 'Belum Mulai'),
        ('berjalan', 'Sedang Berjalan'),
        ('selesai', 'Selesai'),
        ('ditunda', 'Ditunda'),
        ('dibatalkan', 'Dibatalkan'),
    ]

    kode_proyek = models.CharField(max_length=50, unique=True, verbose_name='Kode Proyek')
    nama_proyek = models.CharField(max_length=300, verbose_name='Nama Proyek')
    client = models.ForeignKey(Client, on_delete=models.PROTECT, verbose_name='Klien')
    kategori = models.CharField(max_length=30, choices=KATEGORI_CHOICES, default='konstruksi', verbose_name='Kategori')
    lokasi = models.TextField(verbose_name='Lokasi')
    deskripsi = models.TextField(blank=True, null=True, verbose_name='Deskripsi')
    nilai_kontrak = models.DecimalField(max_digits=15, decimal_places=2, blank=True, null=True, verbose_name='Nilai Kontrak (Rp)')
    tanggal_mulai = models.DateField(verbose_name='Tanggal Mulai')
    deadline = models.DateField(verbose_name='Deadline')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='belum_mulai', verbose_name='Status')
    progress = models.IntegerField(default=0, verbose_name='Progress (%)')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Proyek'
        verbose_name_plural = 'Proyek'
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.kode_proyek}] {self.nama_proyek}"

    def get_status_badge(self):
        badges = {
            'belum_mulai': 'secondary',
            'berjalan': 'primary',
            'selesai': 'success',
            'ditunda': 'warning',
            'dibatalkan': 'danger',
        }
        return badges.get(self.status, 'secondary')

    def get_progress_color(self):
        if self.progress >= 80:
            return 'success'
        elif self.progress >= 50:
            return 'info'
        elif self.progress >= 25:
            return 'warning'
        return 'danger'

    def is_overdue(self):
        if self.status not in ['selesai', 'dibatalkan']:
            return timezone.now().date() > self.deadline
        return False

    def sisa_hari(self):
        delta = self.deadline - timezone.now().date()
        return delta.days


class ProgressUpdate(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='progress_updates', verbose_name='Proyek')
    tanggal = models.DateField(default=timezone.now, verbose_name='Tanggal Update')
    keterangan = models.TextField(verbose_name='Keterangan')
    persentase = models.IntegerField(verbose_name='Persentase (%)')
    updated_by = models.CharField(max_length=100, blank=True, verbose_name='Diupdate oleh')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Update Progress'
        verbose_name_plural = 'Update Progress'
        ordering = ['-tanggal']

    def __str__(self):
        return f"{self.project.kode_proyek} - {self.tanggal} - {self.persentase}%"


class ProjectPhoto(models.Model):
    KATEGORI_CHOICES = [
        ('sebelum', 'Sebelum Pekerjaan'),
        ('proses', 'Proses Pekerjaan'),
        ('sesudah', 'Sesudah Pekerjaan'),
        ('masalah', 'Dokumentasi Masalah'),
        ('lainnya', 'Lainnya'),
    ]

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='photos', verbose_name='Proyek')
    foto = models.ImageField(upload_to='project_photos/%Y/%m/', verbose_name='Foto')
    kategori = models.CharField(max_length=20, choices=KATEGORI_CHOICES, default='proses', verbose_name='Kategori')
    keterangan = models.CharField(max_length=300, blank=True, verbose_name='Keterangan')
    upload_date = models.DateTimeField(auto_now_add=True, verbose_name='Tanggal Upload')

    class Meta:
        verbose_name = 'Foto Proyek'
        verbose_name_plural = 'Foto Proyek'
        ordering = ['-upload_date']

    def __str__(self):
        return f"{self.project.kode_proyek} - {self.get_kategori_display()}"
