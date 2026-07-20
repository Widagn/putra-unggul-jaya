from django.contrib import admin
from .models import Client, Project, ProgressUpdate, ProjectPhoto


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ['nama', 'perusahaan', 'telepon', 'email', 'created_at']
    search_fields = ['nama', 'perusahaan', 'telepon']


class ProgressUpdateInline(admin.TabularInline):
    model = ProgressUpdate
    extra = 0


class ProjectPhotoInline(admin.TabularInline):
    model = ProjectPhoto
    extra = 0


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ['kode_proyek', 'nama_proyek', 'client', 'kategori', 'status', 'progress', 'deadline']
    list_filter = ['status', 'kategori']
    search_fields = ['kode_proyek', 'nama_proyek', 'client__nama']
    inlines = [ProgressUpdateInline, ProjectPhotoInline]


@admin.register(ProgressUpdate)
class ProgressUpdateAdmin(admin.ModelAdmin):
    list_display = ['project', 'tanggal', 'persentase', 'updated_by']
    list_filter = ['tanggal']


@admin.register(ProjectPhoto)
class ProjectPhotoAdmin(admin.ModelAdmin):
    list_display = ['project', 'kategori', 'upload_date']
