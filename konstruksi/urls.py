from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('', views.CustomLoginView.as_view(), name='root'),
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', views.CustomLogoutView.as_view(), name='logout'),

    # Dashboard
    path('dashboard/', views.DashboardView.as_view(), name='dashboard'),

    # Clients
    path('klien/', views.ClientListView.as_view(), name='client-list'),
    path('klien/tambah/', views.ClientCreateView.as_view(), name='client-create'),
    path('klien/<int:pk>/', views.ClientDetailView.as_view(), name='client-detail'),
    path('klien/<int:pk>/edit/', views.ClientUpdateView.as_view(), name='client-update'),
    path('klien/<int:pk>/hapus/', views.ClientDeleteView.as_view(), name='client-delete'),

    # Projects
    path('proyek/', views.ProjectListView.as_view(), name='project-list'),
    path('proyek/tambah/', views.ProjectCreateView.as_view(), name='project-create'),
    path('proyek/<int:pk>/', views.ProjectDetailView.as_view(), name='project-detail'),
    path('proyek/<int:pk>/edit/', views.ProjectUpdateView.as_view(), name='project-update'),
    path('proyek/<int:pk>/hapus/', views.ProjectDeleteView.as_view(), name='project-delete'),

    # Progress
    path('proyek/<int:pk>/progress/', views.ProgressUpdateCreateView.as_view(), name='progress-create'),
    path('progress/<int:pk>/hapus/', views.ProgressUpdateDeleteView.as_view(), name='progress-delete'),

    # Photos
    path('proyek/<int:pk>/foto/', views.ProjectPhotoUploadView.as_view(), name='photo-upload'),
    path('foto/<int:pk>/hapus/', views.ProjectPhotoDeleteView.as_view(), name='photo-delete'),

    # Laporan
    path('laporan/', views.LaporanView.as_view(), name='laporan'),
    path('laporan/export-pdf/', views.export_pdf, name='export-pdf'),
]
