from django import forms
from django.utils import timezone
from .models import Client, Master, Service, Appointment



class ClientForm(forms.ModelForm):
    def clean_full_name(self):
        name = self.cleaned_data['full_name'].strip()
        if not name:
            raise forms.ValidationError("Укажите ФИО клиента.")
        return name

    def clean_phone(self):
        phone = (self.cleaned_data.get('phone') or '').strip()
        if not phone:
            raise forms.ValidationError("Телефон обязателен.")
        digits = ''.join(ch for ch in phone if ch.isdigit())
        if len(digits) < 7 or digits == '0'*len(digits):
            raise forms.ValidationError("Введите корректный телефон (не 0000000).")
        return phone

    class Meta:
        model = Client
        fields = ["full_name", "phone", "notes"]
        widgets = {
            "full_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Иван Иванов"}),
            "phone": forms.TextInput(attrs={"class": "form-control", "placeholder": "+994 xx xxx xxxx"}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }



class MasterForm(forms.ModelForm):
    def clean_full_name(self):
        name = self.cleaned_data['full_name'].strip()
        if not name:
            raise forms.ValidationError("Укажите ФИО мастера.")
        return name

    class Meta:
        model = Master
        fields = ["full_name", "specialty"]



class ServiceForm(forms.ModelForm):
    masters = forms.ModelMultipleChoiceField(
       label="Мастера",
       queryset=Master.objects.all(),
       required=True,
       widget=forms.SelectMultiple(attrs={"class": "form-select", "size": 6}),
    )
    def clean_name(self):
        name = self.cleaned_data['name'].strip()
        if not name:
            raise forms.ValidationError("Укажите название услуги.")
        return name

    class Meta:
        model = Service
        fields = ["name", "duration_min", "price", "masters"]


class AppointmentForm(forms.ModelForm):
    start_time = forms.DateTimeField(
        label="Начало",
        widget=forms.DateTimeInput(
            attrs={"type": "datetime-local"},
            format="%Y-%m-%dT%H:%M", 
        ),
        # initial=timezone.now,
        required=True,
    )

    attended = forms.BooleanField(
       label="Клиент пришёл",
       required=False,
       initial=False,
       widget=forms.CheckboxInput(attrs={"class": "form-check-input"})
    )

    class Meta:
        model = Appointment
        fields = ["client", "master", "service", "start_time", "comment", "attended"]

def __init__(self, *args, **kwargs):
    super().__init__(*args, **kwargs)
    master_id = self.data.get("master") or self.initial.get("master") or self.instance.master_id
    service_id = self.data.get("service") or self.initial.get("service") or self.instance.service_id

    if master_id:
        self.fields["service"].queryset = Service.objects.filter(masters__id=master_id)

    if service_id:
        try:
            s = Service.objects.get(pk=service_id)
            self.fields["master"].queryset = s.masters.all()
        except Service.DoesNotExist:
            pass

    v = self.initial.get("start_time")
    if v:
        try:
            self.initial["start_time"] = v.strftime("%Y-%m-%dT%H:%M")
        except Exception:
            pass
