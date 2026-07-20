from django.urls import path
from . import views

urlpatterns = [
    # Dashboard
    path('', views.DashboardView.as_view(), name='dashboard'),

    # Client URLs
    path('klien/', views.ClientListView.as_view(), name='client_list'),
    path('klien/tambah/', views.ClientCreateView.as_view(), name='client_create'),
    path('klien/<int:pk>/', views.ClientDetailView.as_view(), name='client_detail'),
    path('klien/<int:pk>/edit/', views.ClientUpdateView.as_view(), name='client_update'),
    path('klien/<int:pk>/hapus/', views.ClientDeleteView.as_view(), name='client_delete'),

    # Project URLs
    path('proyek/', views.ProjectListView.as_view(), name='project_list'),
    path('proyek/tambah/', views.ProjectCreateView.as_view(), name='project_create'),
    path('proyek/<int:pk>/', views.ProjectDetailView.as_view(), name='project_detail'),
    path('proyek/<int:pk>/edit/', views.ProjectUpdateView.as_view(), name='project_update'),
    path('proyek/<int:pk>/hapus/', views.ProjectDeleteView.as_view(), name='project_delete'),
    path('proyek/<int:pk>/export-pdf/', views.ExportDetailProyekPDFView.as_view(), name='project_export_pdf'),

    # Progress Update URLs
    path('proyek/<int:project_pk>/progress/tambah/', views.ProgressUpdateCreateView.as_view(), name='progress_create'),
    path('progress/<int:pk>/hapus/', views.ProgressUpdateDeleteView.as_view(), name='progress_delete'),

    # Photo URLs
    path('proyek/<int:project_pk>/foto/upload/', views.ProjectPhotoUploadView.as_view(), name='photo_upload'),
    path('foto/<int:pk>/hapus/', views.ProjectPhotoDeleteView.as_view(), name='photo_delete'),

    # Monitoring
    path('monitoring/', views.MonitoringView.as_view(), name='monitoring'),

    # Laporan
    path('laporan/', views.LaporanView.as_view(), name='laporan'),
    path('laporan/export-pdf/', views.ExportProyekPDFView.as_view(), name='export_pdf'),
]
