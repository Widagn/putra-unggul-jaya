from django import forms
from django.forms import ModelForm
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit, Row, Column, Fieldset, HTML, Div
from .models import Client, Project, ProgressUpdate, ProjectPhoto


class ClientForm(ModelForm):
    class Meta:
        model = Client
        fields = ['nama', 'perusahaan', 'telepon', 'email', 'alamat']
        widgets = {
            'nama': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nama lengkap klien'}),
            'perusahaan': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nama perusahaan klien'}),
            'telepon': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '08xx-xxxx-xxxx'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'email@perusahaan.com'}),
            'alamat': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Alamat lengkap'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Fieldset(
                'Informasi Klien',
                Row(
                    Column('nama', css_class='col-md-6'),
                    Column('perusahaan', css_class='col-md-6'),
                ),
                Row(
                    Column('telepon', css_class='col-md-6'),
                    Column('email', css_class='col-md-6'),
                ),
                'alamat',
            ),
            Div(
                Submit('submit', 'Simpan Data Klien', css_class='btn btn-primary me-2'),
                HTML('<a href="{% url \'client_list\' %}" class="btn btn-secondary">Batal</a>'),
                css_class='mt-3'
            )
        )


class ProjectForm(ModelForm):
    class Meta:
        model = Project
        fields = [
            'kode_proyek', 'nama_proyek', 'client', 'kategori', 'lokasi',
            'deskripsi', 'nilai_kontrak', 'tanggal_mulai', 'deadline',
            'status', 'progress', 'pic'
        ]
        widgets = {
            'kode_proyek': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Contoh: PUJ-2024-001'}),
            'nama_proyek': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nama proyek lengkap'}),
            'client': forms.Select(attrs={'class': 'form-select'}),
            'kategori': forms.Select(attrs={'class': 'form-select'}),
            'lokasi': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Lokasi proyek'}),
            'deskripsi': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Deskripsi singkat proyek'}),
            'nilai_kontrak': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '0'}),
            'tanggal_mulai': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'deadline': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'progress': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 100}),
            'pic': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nama penanggung jawab proyek'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Fieldset(
                'Informasi Dasar Proyek',
                Row(
                    Column('kode_proyek', css_class='col-md-4'),
                    Column('nama_proyek', css_class='col-md-8'),
                ),
                Row(
                    Column('client', css_class='col-md-6'),
                    Column('kategori', css_class='col-md-6'),
                ),
                'lokasi',
                'deskripsi',
            ),
            Fieldset(
                'Detail Kontrak & Jadwal',
                Row(
                    Column('nilai_kontrak', css_class='col-md-4'),
                    Column('tanggal_mulai', css_class='col-md-4'),
                    Column('deadline', css_class='col-md-4'),
                ),
                Row(
                    Column('status', css_class='col-md-4'),
                    Column('progress', css_class='col-md-4'),
                    Column('pic', css_class='col-md-4'),
                ),
            ),
            Div(
                Submit('submit', 'Simpan Proyek', css_class='btn btn-primary me-2'),
                HTML('<a href="{% url \'project_list\' %}" class="btn btn-secondary">Batal</a>'),
                css_class='mt-3'
            )
        )

    def clean(self):
        cleaned_data = super().clean()
        tanggal_mulai = cleaned_data.get('tanggal_mulai')
        deadline = cleaned_data.get('deadline')
        if tanggal_mulai and deadline:
            if deadline < tanggal_mulai:
                raise forms.ValidationError("Deadline tidak boleh lebih awal dari tanggal mulai!")
        return cleaned_data


class ProgressUpdateForm(ModelForm):
    class Meta:
        model = ProgressUpdate
        fields = ['tanggal', 'persentase', 'keterangan', 'kendala']
        widgets = {
            'tanggal': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'persentase': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 100}),
            'keterangan': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Jelaskan pekerjaan yang telah dilakukan...'}),
            'kendala': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Tuliskan kendala yang dihadapi (jika ada)...'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Row(
                Column('tanggal', css_class='col-md-6'),
                Column('persentase', css_class='col-md-6'),
            ),
            'keterangan',
            'kendala',
            Div(
                Submit('submit', 'Simpan Update Progress', css_class='btn btn-success me-2'),
                HTML('<a href="#" onclick="history.back()" class="btn btn-secondary">Batal</a>'),
                css_class='mt-3'
            )
        )


class ProjectPhotoForm(ModelForm):
    class Meta:
        model = ProjectPhoto
        fields = ['foto', 'judul', 'kategori', 'keterangan']
        widgets = {
            'foto': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'judul': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Judul atau nama foto'}),
            'kategori': forms.Select(attrs={'class': 'form-select'}),
            'keterangan': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Keterangan tambahan foto'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            'foto',
            Row(
                Column('judul', css_class='col-md-6'),
                Column('kategori', css_class='col-md-6'),
            ),
            'keterangan',
            Div(
                Submit('submit', 'Upload Foto', css_class='btn btn-primary me-2'),
                HTML('<a href="#" onclick="history.back()" class="btn btn-secondary">Batal</a>'),
                css_class='mt-3'
            )
        )


class ProjectFilterForm(forms.Form):
    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Cari proyek...'})
    )
    status = forms.ChoiceField(
        required=False,
        choices=[('', 'Semua Status')] + Project.STATUS_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    kategori = forms.ChoiceField(
        required=False,
        choices=[('', 'Semua Kategori')] + Project.KATEGORI_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    client = forms.ModelChoiceField(
        queryset=Client.objects.all(),
        required=False,
        empty_label="Semua Klien",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
