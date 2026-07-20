from django import forms
from django.contrib.auth.forms import AuthenticationForm
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit, Row, Column, Field, Div, HTML
from .models import Client, Project, ProgressUpdate, ProjectPhoto


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'})
    )


class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = ['nama', 'perusahaan', 'telepon', 'email', 'alamat']
        widgets = {
            'nama': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nama lengkap klien'}),
            'perusahaan': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nama perusahaan'}),
            'telepon': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '08xxxxxxxxxx'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'email@contoh.com'}),
            'alamat': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Alamat lengkap'}),
        }


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['kode_proyek', 'nama_proyek', 'client', 'kategori', 'lokasi',
                  'deskripsi', 'nilai_kontrak', 'tanggal_mulai', 'deadline', 'status', 'progress']
        widgets = {
            'kode_proyek': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'PUJ-2024-001'}),
            'nama_proyek': forms.TextInput(attrs={'class': 'form-control'}),
            'client': forms.Select(attrs={'class': 'form-select'}),
            'kategori': forms.Select(attrs={'class': 'form-select'}),
            'lokasi': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'deskripsi': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'nilai_kontrak': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '0'}),
            'tanggal_mulai': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'deadline': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'progress': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 100}),
        }


class ProgressUpdateForm(forms.ModelForm):
    class Meta:
        model = ProgressUpdate
        fields = ['tanggal', 'keterangan', 'persentase', 'updated_by']
        widgets = {
            'tanggal': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'keterangan': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Jelaskan perkembangan pekerjaan...'}),
            'persentase': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 100}),
            'updated_by': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nama penanggung jawab'}),
        }

    def clean_persentase(self):
        value = self.cleaned_data.get('persentase')
        if value is not None and (value < 0 or value > 100):
            raise forms.ValidationError('Persentase harus antara 0 dan 100.')
        return value


class ProjectPhotoForm(forms.ModelForm):
    class Meta:
        model = ProjectPhoto
        fields = ['foto', 'kategori', 'keterangan']
        widgets = {
            'foto': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'kategori': forms.Select(attrs={'class': 'form-select'}),
            'keterangan': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Keterangan foto (opsional)'}),
        }


class ProjectFilterForm(forms.Form):
    STATUS_CHOICES = [('', 'Semua Status')] + list(Project.STATUS_CHOICES)
    KATEGORI_CHOICES = [('', 'Semua Kategori')] + list(Project.KATEGORI_CHOICES)

    status = forms.ChoiceField(choices=STATUS_CHOICES, required=False,
                                widget=forms.Select(attrs={'class': 'form-select form-select-sm'}))
    kategori = forms.ChoiceField(choices=KATEGORI_CHOICES, required=False,
                                  widget=forms.Select(attrs={'class': 'form-select form-select-sm'}))
    search = forms.CharField(required=False,
                              widget=forms.TextInput(attrs={'class': 'form-control form-control-sm',
                                                            'placeholder': 'Cari proyek...'}))
