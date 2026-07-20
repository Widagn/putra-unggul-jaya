from django.contrib import admin
from .models import Client, Project, ProgressUpdate, ProjectPhoto


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ['nama', 'perusahaan', 'telepon', 'email', 'created_at']
    search_fields = ['nama', 'perusahaan', 'telepon']
    list_per_page = 20


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ['kode_proyek', 'nama_proyek', 'client', 'kategori', 'status', 'progress', 'deadline']
    list_filter = ['status', 'kategori', 'client']
    search_fields = ['kode_proyek', 'nama_proyek', 'client__nama']
    date_hierarchy = 'tanggal_mulai'
    list_per_page = 20


@admin.register(ProgressUpdate)
class ProgressUpdateAdmin(admin.ModelAdmin):
    list_display = ['project', 'tanggal', 'persentase', 'created_at']
    list_filter = ['project']
    search_fields = ['project__nama_proyek', 'keterangan']
    list_per_page = 20


@admin.register(ProjectPhoto)
class ProjectPhotoAdmin(admin.ModelAdmin):
    list_display = ['project', 'judul', 'kategori', 'upload_date']
    list_filter = ['kategori', 'project']
    list_per_page = 20
