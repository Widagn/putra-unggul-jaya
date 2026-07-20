from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator


class Client(models.Model):
    """Model untuk data klien CV Putra Unggul Jaya"""
    nama = models.CharField(max_length=150, verbose_name="Nama Klien")
    perusahaan = models.CharField(max_length=200, verbose_name="Nama Perusahaan")
    telepon = models.CharField(max_length=20, verbose_name="Nomor Telepon")
    alamat = models.TextField(verbose_name="Alamat")
    email = models.EmailField(blank=True, null=True, verbose_name="Email")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Klien"
        verbose_name_plural = "Klien"
        ordering = ['nama']

    def __str__(self):
        return f"{self.nama} - {self.perusahaan}"

    def get_active_projects_count(self):
        return self.project_set.filter(status__in=['aktif', 'proses']).count()

    def get_total_projects_count(self):
        return self.project_set.count()


class Project(models.Model):
    """Model untuk data proyek"""

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('aktif', 'Aktif'),
        ('proses', 'Dalam Proses'),
        ('selesai', 'Selesai'),
        ('ditunda', 'Ditunda'),
        ('batal', 'Dibatalkan'),
    ]

    KATEGORI_CHOICES = [
        ('konstruksi', 'Konstruksi'),
        ('maintenance_ac', 'Maintenance AC'),
        ('maintenance_bangunan', 'Maintenance Bangunan'),
        ('elektronik', 'Pengadaan Elektronik'),
        ('atk', 'Alat Tulis Kantor'),
        ('interior', 'Interior'),
        ('lainnya', 'Lainnya'),
    ]

    kode_proyek = models.CharField(max_length=50, unique=True, verbose_name="Kode Proyek")
    nama_proyek = models.CharField(max_length=200, verbose_name="Nama Proyek")
    client = models.ForeignKey(Client, on_delete=models.PROTECT, verbose_name="Klien")
    kategori = models.CharField(max_length=30, choices=KATEGORI_CHOICES, default='konstruksi', verbose_name="Kategori")
    lokasi = models.TextField(verbose_name="Lokasi Proyek")
    deskripsi = models.TextField(blank=True, null=True, verbose_name="Deskripsi Proyek")
    nilai_kontrak = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True, verbose_name="Nilai Kontrak (Rp)")
    tanggal_mulai = models.DateField(verbose_name="Tanggal Mulai")
    deadline = models.DateField(verbose_name="Deadline")
    tanggal_selesai = models.DateField(null=True, blank=True, verbose_name="Tanggal Selesai Aktual")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="Status")
    progress = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        verbose_name="Progress (%)"
    )
    pic = models.CharField(max_length=100, blank=True, null=True, verbose_name="PIC / Penanggung Jawab")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Proyek"
        verbose_name_plural = "Proyek"
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.kode_proyek}] {self.nama_proyek}"

    def get_status_badge(self):
        badges = {
            'pending': 'secondary',
            'aktif': 'primary',
            'proses': 'info',
            'selesai': 'success',
            'ditunda': 'warning',
            'batal': 'danger',
        }
        return badges.get(self.status, 'secondary')

    def get_progress_color(self):
        if self.progress < 30:
            return 'danger'
        elif self.progress < 60:
            return 'warning'
        elif self.progress < 90:
            return 'info'
        else:
            return 'success'

    def is_overdue(self):
        from django.utils import timezone
        if self.status not in ['selesai', 'batal']:
            return timezone.now().date() > self.deadline
        return False

    def sisa_hari(self):
        from django.utils import timezone
        delta = self.deadline - timezone.now().date()
        return delta.days

    def get_nilai_kontrak_formatted(self):
        if self.nilai_kontrak:
            return f"Rp {self.nilai_kontrak:,.0f}"
        return "-"


class ProgressUpdate(models.Model):
    """Model untuk update progress proyek"""
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='progress_updates', verbose_name="Proyek")
    tanggal = models.DateField(default=timezone.now, verbose_name="Tanggal Update")
    keterangan = models.TextField(verbose_name="Keterangan Update")
    persentase = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        verbose_name="Persentase Progress (%)"
    )
    kendala = models.TextField(blank=True, null=True, verbose_name="Kendala / Catatan")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Update Progress"
        verbose_name_plural = "Update Progress"
        ordering = ['-tanggal', '-created_at']

    def __str__(self):
        return f"{self.project.kode_proyek} - {self.tanggal} - {self.persentase}%"


class ProjectPhoto(models.Model):
    """Model untuk dokumentasi foto proyek"""

    KATEGORI_CHOICES = [
        ('before', 'Before / Sebelum'),
        ('proses', 'During / Proses'),
        ('after', 'After / Sesudah'),
        ('dokumentasi', 'Dokumentasi Umum'),
        ('kendala', 'Dokumentasi Kendala'),
    ]

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='photos', verbose_name="Proyek")
    foto = models.ImageField(upload_to='project_photos/%Y/%m/', verbose_name="Foto")
    judul = models.CharField(max_length=200, blank=True, null=True, verbose_name="Judul Foto")
    kategori = models.CharField(max_length=20, choices=KATEGORI_CHOICES, default='dokumentasi', verbose_name="Kategori Foto")
    keterangan = models.TextField(blank=True, null=True, verbose_name="Keterangan")
    upload_date = models.DateTimeField(auto_now_add=True, verbose_name="Tanggal Upload")

    class Meta:
        verbose_name = "Foto Proyek"
        verbose_name_plural = "Foto Proyek"
        ordering = ['-upload_date']

    def __str__(self):
        return f"{self.project.kode_proyek} - {self.kategori} - {self.upload_date.strftime('%d/%m/%Y')}"
