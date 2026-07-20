from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView, View
)
from django.urls import reverse_lazy
from django.db.models import Count, Avg, Q
from django.utils import timezone
from django.http import HttpResponse
from django.template.loader import get_template
import json

from .models import Client, Project, ProgressUpdate, ProjectPhoto
from .forms import (
    LoginForm, ClientForm, ProjectForm, ProgressUpdateForm,
    ProjectPhotoForm, ProjectFilterForm
)


# ===== AUTH VIEWS =====

class CustomLoginView(LoginView):
    template_name = 'konstruksi/login.html'
    form_class = LoginForm
    redirect_authenticated_user = True

    def form_invalid(self, form):
        messages.error(self.request, 'Username atau password salah.')
        return super().form_invalid(form)


class CustomLogoutView(LogoutView):
    next_page = reverse_lazy('login')


# ===== DASHBOARD =====

class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'konstruksi/dashboard.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        today = timezone.now().date()

        projects = Project.objects.all()
        ctx['total_proyek'] = projects.count()
        ctx['proyek_berjalan'] = projects.filter(status='berjalan').count()
        ctx['proyek_selesai'] = projects.filter(status='selesai').count()
        ctx['total_klien'] = Client.objects.count()

        ctx['proyek_terbaru'] = projects.order_by('-created_at')[:5]
        ctx['proyek_deadline'] = projects.filter(
            status='berjalan',
            deadline__gte=today
        ).order_by('deadline')[:5]

        overdue = [p for p in projects.filter(status='berjalan') if p.is_overdue()]
        ctx['proyek_overdue'] = overdue[:5]
        ctx['total_overdue'] = len(overdue)

        # Chart data: status
        status_data = projects.values('status').annotate(total=Count('id'))
        status_labels = [s['status'].replace('_', ' ').title() for s in status_data]
        status_counts = [s['total'] for s in status_data]
        ctx['chart_status_labels'] = json.dumps(status_labels)
        ctx['chart_status_data'] = json.dumps(status_counts)

        # Chart data: kategori
        kat_data = projects.values('kategori').annotate(total=Count('id'))
        kat_labels = [k['kategori'].replace('_', ' ').title() for k in kat_data]
        kat_counts = [k['total'] for k in kat_data]
        ctx['chart_kat_labels'] = json.dumps(kat_labels)
        ctx['chart_kat_data'] = json.dumps(kat_counts)

        # Progress updates terbaru
        ctx['recent_updates'] = ProgressUpdate.objects.select_related('project').order_by('-created_at')[:8]

        return ctx


# ===== CLIENT VIEWS =====

class ClientListView(LoginRequiredMixin, ListView):
    model = Client
    template_name = 'konstruksi/client_list.html'
    context_object_name = 'clients'
    paginate_by = 10

    def get_queryset(self):
        qs = super().get_queryset()
        search = self.request.GET.get('search', '')
        if search:
            qs = qs.filter(
                Q(nama__icontains=search) |
                Q(perusahaan__icontains=search) |
                Q(telepon__icontains=search)
            )
        return qs.annotate(jumlah_proyek=Count('project'))

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['search'] = self.request.GET.get('search', '')
        return ctx


class ClientDetailView(LoginRequiredMixin, DetailView):
    model = Client
    template_name = 'konstruksi/client_detail.html'
    context_object_name = 'client'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['projects'] = self.object.project_set.all()
        return ctx


class ClientCreateView(LoginRequiredMixin, CreateView):
    model = Client
    form_class = ClientForm
    template_name = 'konstruksi/client_form.html'
    success_url = reverse_lazy('client-list')

    def form_valid(self, form):
        messages.success(self.request, 'Data klien berhasil ditambahkan.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['title'] = 'Tambah Klien'
        ctx['action'] = 'Simpan'
        return ctx


class ClientUpdateView(LoginRequiredMixin, UpdateView):
    model = Client
    form_class = ClientForm
    template_name = 'konstruksi/client_form.html'
    success_url = reverse_lazy('client-list')

    def form_valid(self, form):
        messages.success(self.request, 'Data klien berhasil diperbarui.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['title'] = 'Edit Klien'
        ctx['action'] = 'Update'
        return ctx


class ClientDeleteView(LoginRequiredMixin, DeleteView):
    model = Client
    template_name = 'konstruksi/confirm_delete.html'
    success_url = reverse_lazy('client-list')

    def form_valid(self, form):
        messages.success(self.request, 'Data klien berhasil dihapus.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['title'] = 'Hapus Klien'
        ctx['object_name'] = str(self.object)
        ctx['back_url'] = reverse_lazy('client-list')
        return ctx


# ===== PROJECT VIEWS =====

class ProjectListView(LoginRequiredMixin, ListView):
    model = Project
    template_name = 'konstruksi/project_list.html'
    context_object_name = 'projects'
    paginate_by = 10

    def get_queryset(self):
        qs = super().get_queryset().select_related('client')
        form = ProjectFilterForm(self.request.GET)
        if form.is_valid():
            if form.cleaned_data['status']:
                qs = qs.filter(status=form.cleaned_data['status'])
            if form.cleaned_data['kategori']:
                qs = qs.filter(kategori=form.cleaned_data['kategori'])
            if form.cleaned_data['search']:
                s = form.cleaned_data['search']
                qs = qs.filter(
                    Q(kode_proyek__icontains=s) |
                    Q(nama_proyek__icontains=s) |
                    Q(client__nama__icontains=s) |
                    Q(lokasi__icontains=s)
                )
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['filter_form'] = ProjectFilterForm(self.request.GET)
        return ctx


class ProjectDetailView(LoginRequiredMixin, DetailView):
    model = Project
    template_name = 'konstruksi/project_detail.html'
    context_object_name = 'project'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['progress_updates'] = self.object.progress_updates.all()
        ctx['photos'] = self.object.photos.all()
        ctx['progress_form'] = ProgressUpdateForm(initial={
            'tanggal': timezone.now().date(),
            'persentase': self.object.progress,
        })
        ctx['photo_form'] = ProjectPhotoForm()

        # Chart data progress history
        updates = self.object.progress_updates.order_by('tanggal')
        ctx['chart_dates'] = json.dumps([str(u.tanggal) for u in updates])
        ctx['chart_progress'] = json.dumps([u.persentase for u in updates])
        return ctx


class ProjectCreateView(LoginRequiredMixin, CreateView):
    model = Project
    form_class = ProjectForm
    template_name = 'konstruksi/project_form.html'
    success_url = reverse_lazy('project-list')

    def form_valid(self, form):
        messages.success(self.request, f'Proyek {form.instance.kode_proyek} berhasil dibuat.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['title'] = 'Tambah Proyek'
        ctx['action'] = 'Simpan'
        return ctx


class ProjectUpdateView(LoginRequiredMixin, UpdateView):
    model = Project
    form_class = ProjectForm
    template_name = 'konstruksi/project_form.html'

    def get_success_url(self):
        return reverse_lazy('project-detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, 'Data proyek berhasil diperbarui.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['title'] = 'Edit Proyek'
        ctx['action'] = 'Update'
        return ctx


class ProjectDeleteView(LoginRequiredMixin, DeleteView):
    model = Project
    template_name = 'konstruksi/confirm_delete.html'
    success_url = reverse_lazy('project-list')

    def form_valid(self, form):
        messages.success(self.request, 'Proyek berhasil dihapus.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['title'] = 'Hapus Proyek'
        ctx['object_name'] = str(self.object)
        ctx['back_url'] = reverse_lazy('project-list')
        return ctx


# ===== PROGRESS UPDATE =====

class ProgressUpdateCreateView(LoginRequiredMixin, View):
    def post(self, request, pk):
        project = get_object_or_404(Project, pk=pk)
        form = ProgressUpdateForm(request.POST)
        if form.is_valid():
            update = form.save(commit=False)
            update.project = project
            if not update.updated_by:
                update.updated_by = request.user.get_full_name() or request.user.username
            update.save()
            # Update project progress
            project.progress = update.persentase
            if update.persentase == 100:
                project.status = 'selesai'
            elif update.persentase > 0 and project.status == 'belum_mulai':
                project.status = 'berjalan'
            project.save()
            messages.success(request, f'Progress diperbarui menjadi {update.persentase}%.')
        else:
            messages.error(request, 'Gagal menyimpan update progress.')
        return redirect('project-detail', pk=pk)


class ProgressUpdateDeleteView(LoginRequiredMixin, DeleteView):
    model = ProgressUpdate
    template_name = 'konstruksi/confirm_delete.html'

    def get_success_url(self):
        return reverse_lazy('project-detail', kwargs={'pk': self.object.project.pk})

    def form_valid(self, form):
        messages.success(self.request, 'Update progress berhasil dihapus.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['title'] = 'Hapus Update Progress'
        ctx['object_name'] = str(self.object)
        ctx['back_url'] = reverse_lazy('project-detail', kwargs={'pk': self.object.project.pk})
        return ctx


# ===== PHOTO UPLOAD =====

class ProjectPhotoUploadView(LoginRequiredMixin, View):
    def post(self, request, pk):
        project = get_object_or_404(Project, pk=pk)
        form = ProjectPhotoForm(request.POST, request.FILES)
        if form.is_valid():
            photo = form.save(commit=False)
            photo.project = project
            photo.save()
            messages.success(request, 'Foto berhasil diupload.')
        else:
            messages.error(request, 'Gagal mengupload foto. Pastikan file adalah gambar.')
        return redirect('project-detail', pk=pk)


class ProjectPhotoDeleteView(LoginRequiredMixin, DeleteView):
    model = ProjectPhoto
    template_name = 'konstruksi/confirm_delete.html'

    def get_success_url(self):
        return reverse_lazy('project-detail', kwargs={'pk': self.object.project.pk})

    def form_valid(self, form):
        # Delete actual file
        if self.object.foto:
            import os
            if os.path.isfile(self.object.foto.path):
                os.remove(self.object.foto.path)
        messages.success(self.request, 'Foto berhasil dihapus.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['title'] = 'Hapus Foto'
        ctx['object_name'] = str(self.object)
        ctx['back_url'] = reverse_lazy('project-detail', kwargs={'pk': self.object.project.pk})
        return ctx


# ===== LAPORAN =====

class LaporanView(LoginRequiredMixin, TemplateView):
    template_name = 'konstruksi/laporan.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        projects = Project.objects.select_related('client').all()

        status_filter = self.request.GET.get('status', '')
        kategori_filter = self.request.GET.get('kategori', '')

        if status_filter:
            projects = projects.filter(status=status_filter)
        if kategori_filter:
            projects = projects.filter(kategori=kategori_filter)

        ctx['projects'] = projects
        ctx['status_filter'] = status_filter
        ctx['kategori_filter'] = kategori_filter
        ctx['status_choices'] = Project.STATUS_CHOICES
        ctx['kategori_choices'] = Project.KATEGORI_CHOICES
        ctx['total'] = projects.count()
        ctx['selesai'] = projects.filter(status='selesai').count()
        ctx['berjalan'] = projects.filter(status='berjalan').count()
        ctx['avg_progress'] = projects.aggregate(avg=Avg('progress'))['avg'] or 0
        return ctx


@login_required
def export_pdf(request):
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    import io

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(A4),
                             rightMargin=1.5*cm, leftMargin=1.5*cm,
                             topMargin=1.5*cm, bottomMargin=1.5*cm)

    styles = getSampleStyleSheet()
    elements = []

    # Title
    title_style = ParagraphStyle('Title', parent=styles['Title'],
                                  fontSize=14, spaceAfter=4, alignment=TA_CENTER,
                                  textColor=colors.HexColor('#1a3c6e'))
    sub_style = ParagraphStyle('Sub', parent=styles['Normal'],
                                fontSize=10, spaceAfter=12, alignment=TA_CENTER,
                                textColor=colors.HexColor('#555555'))

    elements.append(Paragraph('CV PUTRA UNGGUL JAYA', title_style))
    elements.append(Paragraph('Laporan Monitoring Progress Proyek Konstruksi & Interior', sub_style))
    elements.append(Paragraph(f'Dicetak pada: {timezone.now().strftime("%d %B %Y %H:%M")}', sub_style))
    elements.append(Spacer(1, 0.3*cm))

    # Filter
    status_filter = request.GET.get('status', '')
    kategori_filter = request.GET.get('kategori', '')

    projects = Project.objects.select_related('client').all()
    if status_filter:
        projects = projects.filter(status=status_filter)
    if kategori_filter:
        projects = projects.filter(kategori=kategori_filter)

    # Table header
    header = ['No', 'Kode Proyek', 'Nama Proyek', 'Klien', 'Kategori',
              'Lokasi', 'Tgl Mulai', 'Deadline', 'Status', 'Progress']

    data = [header]
    for i, p in enumerate(projects, 1):
        data.append([
            str(i),
            p.kode_proyek,
            Paragraph(p.nama_proyek, styles['Normal']),
            p.client.nama,
            p.get_kategori_display(),
            Paragraph(p.lokasi[:40], styles['Normal']),
            p.tanggal_mulai.strftime('%d/%m/%Y'),
            p.deadline.strftime('%d/%m/%Y'),
            p.get_status_display(),
            f'{p.progress}%',
        ])

    col_widths = [1*cm, 2.5*cm, 5*cm, 3*cm, 3*cm, 3.5*cm, 2.2*cm, 2.2*cm, 2.5*cm, 1.8*cm]

    table = Table(data, colWidths=col_widths, repeatRows=1)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a3c6e')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f0f4ff')]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cccccc')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ALIGN', (0, 0), (0, -1), 'CENTER'),
        ('ALIGN', (-1, 0), (-1, -1), 'CENTER'),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    elements.append(table)

    doc.build(elements)
    buffer.seek(0)

    response = HttpResponse(buffer, content_type='application/pdf')
    filename = f'laporan_proyek_puj_{timezone.now().strftime("%Y%m%d")}.pdf'
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response
