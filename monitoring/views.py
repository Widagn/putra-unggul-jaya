from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView
)
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse_lazy
from django.db.models import Q, Count, Avg
from django.http import HttpResponse, JsonResponse
from django.utils import timezone
from django.core.paginator import Paginator
import json

from .models import Client, Project, ProgressUpdate, ProjectPhoto
from .forms import (
    ClientForm, ProjectForm, ProgressUpdateForm,
    ProjectPhotoForm, ProjectFilterForm
)


# ============================================================
# DASHBOARD
# ============================================================

class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'monitoring/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        today = timezone.now().date()

        # Statistik Utama
        context['total_proyek'] = Project.objects.count()
        context['proyek_aktif'] = Project.objects.filter(status__in=['aktif', 'proses']).count()
        context['proyek_selesai'] = Project.objects.filter(status='selesai').count()
        context['total_klien'] = Client.objects.count()

        # Proyek terlambat
        context['proyek_terlambat'] = Project.objects.filter(
            deadline__lt=today,
            status__in=['aktif', 'proses', 'pending']
        ).count()

        # Proyek terbaru
        context['recent_projects'] = Project.objects.select_related('client').order_by('-created_at')[:5]

        # Update progress terbaru
        context['recent_updates'] = ProgressUpdate.objects.select_related(
            'project', 'project__client'
        ).order_by('-tanggal', '-created_at')[:5]

        # Proyek mendekati deadline (7 hari ke depan)
        context['upcoming_deadlines'] = Project.objects.filter(
            deadline__gte=today,
            deadline__lte=today + timezone.timedelta(days=7),
            status__in=['aktif', 'proses', 'pending']
        ).order_by('deadline')

        # Data Chart - Status Proyek
        status_data = Project.objects.values('status').annotate(count=Count('id'))
        status_labels = []
        status_counts = []
        status_colors = {
            'pending': '#6c757d',
            'aktif': '#0d6efd',
            'proses': '#0dcaf0',
            'selesai': '#198754',
            'ditunda': '#ffc107',
            'batal': '#dc3545',
        }
        chart_colors = []
        for item in status_data:
            status_labels.append(dict(Project.STATUS_CHOICES).get(item['status'], item['status']))
            status_counts.append(item['count'])
            chart_colors.append(status_colors.get(item['status'], '#6c757d'))

        context['chart_status_labels'] = json.dumps(status_labels)
        context['chart_status_data'] = json.dumps(status_counts)
        context['chart_status_colors'] = json.dumps(chart_colors)

        # Data Chart - Proyek per Kategori
        kategori_data = Project.objects.values('kategori').annotate(count=Count('id'))
        context['chart_kategori_labels'] = json.dumps([
            dict(Project.KATEGORI_CHOICES).get(item['kategori'], item['kategori'])
            for item in kategori_data
        ])
        context['chart_kategori_data'] = json.dumps([item['count'] for item in kategori_data])

        # Data Chart - Progress rata-rata per kategori
        progress_data = Project.objects.values('kategori').annotate(avg_progress=Avg('progress'))
        context['chart_progress_labels'] = json.dumps([
            dict(Project.KATEGORI_CHOICES).get(item['kategori'], item['kategori'])
            for item in progress_data
        ])
        context['chart_progress_data'] = json.dumps([
            round(item['avg_progress'] or 0, 1) for item in progress_data
        ])

        return context


# ============================================================
# CLIENT VIEWS
# ============================================================

class ClientListView(LoginRequiredMixin, ListView):
    model = Client
    template_name = 'monitoring/client_list.html'
    context_object_name = 'clients'
    paginate_by = 10

    def get_queryset(self):
        queryset = Client.objects.annotate(total_proyek=Count('project'))
        search = self.request.GET.get('search', '')
        if search:
            queryset = queryset.filter(
                Q(nama__icontains=search) |
                Q(perusahaan__icontains=search) |
                Q(telepon__icontains=search)
            )
        return queryset.order_by('nama')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search'] = self.request.GET.get('search', '')
        return context


class ClientDetailView(LoginRequiredMixin, DetailView):
    model = Client
    template_name = 'monitoring/client_detail.html'
    context_object_name = 'client'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['projects'] = self.object.project_set.order_by('-created_at')
        return context


class ClientCreateView(LoginRequiredMixin, CreateView):
    model = Client
    form_class = ClientForm
    template_name = 'monitoring/client_form.html'
    success_url = reverse_lazy('client_list')

    def form_valid(self, form):
        messages.success(self.request, f'Klien "{form.instance.nama}" berhasil ditambahkan!')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Tambah Klien Baru'
        context['action'] = 'Tambah'
        return context


class ClientUpdateView(LoginRequiredMixin, UpdateView):
    model = Client
    form_class = ClientForm
    template_name = 'monitoring/client_form.html'
    success_url = reverse_lazy('client_list')

    def form_valid(self, form):
        messages.success(self.request, f'Data klien "{form.instance.nama}" berhasil diperbarui!')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Edit Data Klien'
        context['action'] = 'Update'
        return context


class ClientDeleteView(LoginRequiredMixin, DeleteView):
    model = Client
    template_name = 'monitoring/client_confirm_delete.html'
    success_url = reverse_lazy('client_list')

    def form_valid(self, form):
        nama = self.object.nama
        messages.success(self.request, f'Klien "{nama}" berhasil dihapus!')
        return super().form_valid(form)


# ============================================================
# PROJECT VIEWS
# ============================================================

class ProjectListView(LoginRequiredMixin, ListView):
    model = Project
    template_name = 'monitoring/project_list.html'
    context_object_name = 'projects'
    paginate_by = 10

    def get_queryset(self):
        queryset = Project.objects.select_related('client').order_by('-created_at')
        form = ProjectFilterForm(self.request.GET)
        if form.is_valid():
            search = form.cleaned_data.get('search')
            status = form.cleaned_data.get('status')
            kategori = form.cleaned_data.get('kategori')
            client = form.cleaned_data.get('client')
            if search:
                queryset = queryset.filter(
                    Q(nama_proyek__icontains=search) |
                    Q(kode_proyek__icontains=search) |
                    Q(lokasi__icontains=search) |
                    Q(client__nama__icontains=search)
                )
            if status:
                queryset = queryset.filter(status=status)
            if kategori:
                queryset = queryset.filter(kategori=kategori)
            if client:
                queryset = queryset.filter(client=client)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filter_form'] = ProjectFilterForm(self.request.GET)
        context['today'] = timezone.now().date()
        return context


class ProjectDetailView(LoginRequiredMixin, DetailView):
    model = Project
    template_name = 'monitoring/project_detail.html'
    context_object_name = 'project'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        project = self.object
        context['progress_updates'] = project.progress_updates.order_by('-tanggal')
        context['photos'] = project.photos.order_by('-upload_date')
        context['photos_before'] = project.photos.filter(kategori='before')
        context['photos_proses'] = project.photos.filter(kategori='proses')
        context['photos_after'] = project.photos.filter(kategori='after')
        context['progress_form'] = ProgressUpdateForm()
        context['photo_form'] = ProjectPhotoForm()
        context['today'] = timezone.now().date()

        # Data chart progress timeline
        updates = project.progress_updates.order_by('tanggal')
        context['chart_dates'] = json.dumps([str(u.tanggal) for u in updates])
        context['chart_percentages'] = json.dumps([u.persentase for u in updates])

        return context


class ProjectCreateView(LoginRequiredMixin, CreateView):
    model = Project
    form_class = ProjectForm
    template_name = 'monitoring/project_form.html'
    success_url = reverse_lazy('project_list')

    def form_valid(self, form):
        messages.success(self.request, f'Proyek "{form.instance.nama_proyek}" berhasil ditambahkan!')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Tambah Proyek Baru'
        context['action'] = 'Tambah'
        return context


class ProjectUpdateView(LoginRequiredMixin, UpdateView):
    model = Project
    form_class = ProjectForm
    template_name = 'monitoring/project_form.html'

    def get_success_url(self):
        return reverse_lazy('project_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, f'Proyek "{form.instance.nama_proyek}" berhasil diperbarui!')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Edit Proyek'
        context['action'] = 'Update'
        return context


class ProjectDeleteView(LoginRequiredMixin, DeleteView):
    model = Project
    template_name = 'monitoring/project_confirm_delete.html'
    success_url = reverse_lazy('project_list')

    def form_valid(self, form):
        nama = self.object.nama_proyek
        messages.success(self.request, f'Proyek "{nama}" berhasil dihapus!')
        return super().form_valid(form)


# ============================================================
# PROGRESS UPDATE VIEWS
# ============================================================

class ProgressUpdateCreateView(LoginRequiredMixin, View):
    def post(self, request, project_pk):
        project = get_object_or_404(Project, pk=project_pk)
        form = ProgressUpdateForm(request.POST)
        if form.is_valid():
            progress_update = form.save(commit=False)
            progress_update.project = project
            progress_update.save()
            # Update progress project
            project.progress = form.cleaned_data['persentase']
            if form.cleaned_data['persentase'] == 100:
                project.status = 'selesai'
                project.tanggal_selesai = form.cleaned_data['tanggal']
            elif project.status == 'pending':
                project.status = 'aktif'
            project.save()
            messages.success(request, f'Progress proyek berhasil diupdate ke {form.cleaned_data["persentase"]}%!')
        else:
            messages.error(request, 'Gagal menyimpan update progress. Periksa kembali data yang diisi.')
        return redirect('project_detail', pk=project_pk)


class ProgressUpdateDeleteView(LoginRequiredMixin, DeleteView):
    model = ProgressUpdate
    template_name = 'monitoring/progress_confirm_delete.html'

    def get_success_url(self):
        return reverse_lazy('project_detail', kwargs={'pk': self.object.project.pk})

    def form_valid(self, form):
        project = self.object.project
        messages.success(self.request, 'Update progress berhasil dihapus!')
        response = super().form_valid(form)
        # Recalculate progress from latest update
        latest = project.progress_updates.order_by('-tanggal').first()
        if latest:
            project.progress = latest.persentase
            project.save()
        return response


# ============================================================
# PROJECT PHOTO VIEWS
# ============================================================

class ProjectPhotoUploadView(LoginRequiredMixin, View):
    def post(self, request, project_pk):
        project = get_object_or_404(Project, pk=project_pk)
        form = ProjectPhotoForm(request.POST, request.FILES)
        if form.is_valid():
            photo = form.save(commit=False)
            photo.project = project
            photo.save()
            messages.success(request, 'Foto berhasil diupload!')
        else:
            messages.error(request, 'Gagal mengupload foto. Pastikan format file adalah gambar.')
        return redirect('project_detail', pk=project_pk)


class ProjectPhotoDeleteView(LoginRequiredMixin, DeleteView):
    model = ProjectPhoto
    template_name = 'monitoring/photo_confirm_delete.html'

    def get_success_url(self):
        return reverse_lazy('project_detail', kwargs={'pk': self.object.project.pk})

    def form_valid(self, form):
        messages.success(self.request, 'Foto berhasil dihapus!')
        return super().form_valid(form)


# ============================================================
# MONITORING VIEW
# ============================================================

class MonitoringView(LoginRequiredMixin, TemplateView):
    template_name = 'monitoring/monitoring.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        today = timezone.now().date()

        context['projects_aktif'] = Project.objects.filter(
            status__in=['aktif', 'proses']
        ).select_related('client').order_by('deadline')

        context['projects_terlambat'] = Project.objects.filter(
            deadline__lt=today,
            status__in=['aktif', 'proses', 'pending']
        ).select_related('client').order_by('deadline')

        context['projects_selesai'] = Project.objects.filter(
            status='selesai'
        ).select_related('client').order_by('-tanggal_selesai')[:10]

        context['today'] = today
        return context


# ============================================================
# LAPORAN & EXPORT PDF
# ============================================================

class LaporanView(LoginRequiredMixin, TemplateView):
    template_name = 'monitoring/laporan.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['clients'] = Client.objects.all()
        context['status_choices'] = Project.STATUS_CHOICES
        context['kategori_choices'] = Project.KATEGORI_CHOICES
        return context


class ExportProyekPDFView(LoginRequiredMixin, View):
    def get(self, request):
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, HRFlowable
        from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
        import io

        # Filter
        status_filter = request.GET.get('status', '')
        kategori_filter = request.GET.get('kategori', '')
        client_filter = request.GET.get('client', '')

        projects = Project.objects.select_related('client').order_by('status', 'deadline')
        if status_filter:
            projects = projects.filter(status=status_filter)
        if kategori_filter:
            projects = projects.filter(kategori=kategori_filter)
        if client_filter:
            projects = projects.filter(client_id=client_filter)

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=landscape(A4),
            rightMargin=1.5*cm,
            leftMargin=1.5*cm,
            topMargin=2*cm,
            bottomMargin=1.5*cm
        )

        styles = getSampleStyleSheet()
        elements = []

        # Header
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=16,
            spaceAfter=4,
            alignment=TA_CENTER,
            textColor=colors.HexColor('#1a237e'),
            fontName='Helvetica-Bold'
        )
        subtitle_style = ParagraphStyle(
            'CustomSubtitle',
            parent=styles['Normal'],
            fontSize=10,
            alignment=TA_CENTER,
            textColor=colors.HexColor('#455a64')
        )

        elements.append(Paragraph("CV PUTRA UNGGUL JAYA", title_style))
        elements.append(Paragraph(
            "Laporan Monitoring Progress Proyek Konstruksi dan Interior",
            subtitle_style
        ))
        elements.append(Paragraph(
            f"Tanggal Cetak: {timezone.now().strftime('%d %B %Y %H:%M')} WIB",
            subtitle_style
        ))
        elements.append(Spacer(1, 0.3*cm))
        elements.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#1a237e')))
        elements.append(Spacer(1, 0.5*cm))

        # Summary
        summary_style = ParagraphStyle(
            'Summary',
            parent=styles['Normal'],
            fontSize=9,
            textColor=colors.HexColor('#37474f')
        )
        total = projects.count()
        selesai = projects.filter(status='selesai').count()
        aktif = projects.filter(status__in=['aktif', 'proses']).count()
        elements.append(Paragraph(
            f"Total Proyek: <b>{total}</b> | Aktif: <b>{aktif}</b> | Selesai: <b>{selesai}</b>",
            summary_style
        ))
        elements.append(Spacer(1, 0.3*cm))

        # Table
        col_style = ParagraphStyle('col', parent=styles['Normal'], fontSize=8)
        header_data = [['No', 'Kode Proyek', 'Nama Proyek', 'Klien', 'Kategori', 'Lokasi', 'Mulai', 'Deadline', 'Status', 'Progress']]
        table_data = header_data

        for i, p in enumerate(projects, 1):
            status_text = dict(Project.STATUS_CHOICES).get(p.status, p.status)
            kategori_text = dict(Project.KATEGORI_CHOICES).get(p.kategori, p.kategori)
            table_data.append([
                str(i),
                Paragraph(p.kode_proyek, col_style),
                Paragraph(p.nama_proyek, col_style),
                Paragraph(str(p.client.nama), col_style),
                Paragraph(kategori_text, col_style),
                Paragraph(p.lokasi[:40], col_style),
                p.tanggal_mulai.strftime('%d/%m/%Y'),
                p.deadline.strftime('%d/%m/%Y'),
                status_text,
                f"{p.progress}%",
            ])

        col_widths = [1*cm, 2.5*cm, 5*cm, 3.5*cm, 3*cm, 4*cm, 2*cm, 2*cm, 2*cm, 1.5*cm]
        table = Table(table_data, colWidths=col_widths, repeatRows=1)

        table_style = TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a237e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 8),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('FONTSIZE', (0, 1), (-1, -1), 7),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')]),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#bdbdbd')),
            ('ALIGN', (0, 1), (0, -1), 'CENTER'),
            ('ALIGN', (-1, 1), (-1, -1), 'CENTER'),
            ('ALIGN', (-2, 1), (-2, -1), 'CENTER'),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ])
        table.setStyle(table_style)
        elements.append(table)

        # Footer
        elements.append(Spacer(1, 0.5*cm))
        elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#bdbdbd')))
        footer_style = ParagraphStyle(
            'Footer',
            parent=styles['Normal'],
            fontSize=7,
            alignment=TA_CENTER,
            textColor=colors.grey
        )
        elements.append(Paragraph(
            "Dokumen ini dicetak oleh Sistem Monitoring CV Putra Unggul Jaya - Bersifat Rahasia",
            footer_style
        ))

        doc.build(elements)
        buffer.seek(0)
        response = HttpResponse(buffer, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="laporan-proyek-{timezone.now().strftime("%Y%m%d")}.pdf"'
        return response


class ExportDetailProyekPDFView(LoginRequiredMixin, View):
    def get(self, request, pk):
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, HRFlowable
        from reportlab.lib.enums import TA_CENTER, TA_LEFT
        import io

        project = get_object_or_404(Project, pk=pk)
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=2*cm, leftMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm)
        styles = getSampleStyleSheet()
        elements = []

        title_style = ParagraphStyle('T', parent=styles['Heading1'], fontSize=14, alignment=TA_CENTER,
                                     textColor=colors.HexColor('#1a237e'), spaceAfter=2)
        label_style = ParagraphStyle('L', parent=styles['Normal'], fontSize=9, textColor=colors.HexColor('#455a64'))
        value_style = ParagraphStyle('V', parent=styles['Normal'], fontSize=9, fontName='Helvetica-Bold')
        section_style = ParagraphStyle('S', parent=styles['Heading2'], fontSize=10,
                                        textColor=colors.HexColor('#1a237e'), spaceBefore=8)

        elements.append(Paragraph("CV PUTRA UNGGUL JAYA", title_style))
        elements.append(Paragraph("Laporan Detail Proyek", ParagraphStyle(
            'ST', parent=styles['Normal'], fontSize=10, alignment=TA_CENTER, textColor=colors.grey)))
        elements.append(Spacer(1, 0.3*cm))
        elements.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#1a237e')))
        elements.append(Spacer(1, 0.4*cm))

        # Info Proyek
        info_data = [
            ['Kode Proyek', ':', project.kode_proyek, 'Status', ':', dict(Project.STATUS_CHOICES).get(project.status)],
            ['Nama Proyek', ':', project.nama_proyek, 'Progress', ':', f"{project.progress}%"],
            ['Klien', ':', project.client.nama, 'Kategori', ':', dict(Project.KATEGORI_CHOICES).get(project.kategori)],
            ['Perusahaan', ':', project.client.perusahaan, 'Nilai Kontrak', ':', project.get_nilai_kontrak_formatted()],
            ['Lokasi', ':', project.lokasi, 'Tgl Mulai', ':', project.tanggal_mulai.strftime('%d/%m/%Y')],
            ['PIC', ':', project.pic or '-', 'Deadline', ':', project.deadline.strftime('%d/%m/%Y')],
        ]

        info_table = Table(info_data, colWidths=[3.5*cm, 0.5*cm, 6.5*cm, 3*cm, 0.5*cm, 3.5*cm])
        info_table.setStyle(TableStyle([
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (3, 0), (3, -1), 'Helvetica-Bold'),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ]))
        elements.append(info_table)
        elements.append(Spacer(1, 0.4*cm))

        # Progress Updates
        elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#90caf9')))
        elements.append(Paragraph("Riwayat Update Progress", section_style))

        updates = project.progress_updates.order_by('tanggal')
        if updates.exists():
            upd_data = [['Tanggal', 'Progress', 'Keterangan', 'Kendala']]
            for u in updates:
                p_style = ParagraphStyle('p', parent=styles['Normal'], fontSize=7)
                upd_data.append([
                    u.tanggal.strftime('%d/%m/%Y'),
                    f"{u.persentase}%",
                    Paragraph(u.keterangan, p_style),
                    Paragraph(u.kendala or '-', p_style),
                ])
            upd_table = Table(upd_data, colWidths=[2.5*cm, 2*cm, 7.5*cm, 5.5*cm])
            upd_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a237e')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 7),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#bdbdbd')),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')]),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('TOPPADDING', (0, 0), (-1, -1), 4),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ]))
            elements.append(upd_table)
        else:
            elements.append(Paragraph("Belum ada update progress.", label_style))

        elements.append(Spacer(1, 0.5*cm))
        elements.append(HRFlowable(width="100%", thickness=1, color=colors.grey))
        elements.append(Paragraph(
            f"Dicetak pada: {timezone.now().strftime('%d %B %Y %H:%M')} WIB | CV Putra Unggul Jaya",
            ParagraphStyle('ft', parent=styles['Normal'], fontSize=7, alignment=TA_CENTER, textColor=colors.grey)
        ))

        doc.build(elements)
        buffer.seek(0)
        response = HttpResponse(buffer, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="detail-proyek-{project.kode_proyek}-{timezone.now().strftime("%Y%m%d")}.pdf"'
        return response
