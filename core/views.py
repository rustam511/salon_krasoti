from django.db.models import Max, Min, OuterRef, Subquery, Count
from django.db import models
from django.shortcuts import render
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.contrib import messages
from django.shortcuts import redirect
from .models import Client, Master, Service, Appointment
from .forms import ClientForm, MasterForm, ServiceForm, AppointmentForm
from datetime import datetime, time, timedelta
from django.utils import timezone
from django.views.generic import TemplateView
from django.utils import timezone
from django.db.models import ProtectedError
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login as auth_login
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.views.generic import DeleteView
from django.urls import reverse_lazy

def register(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            return redirect("index")
    else:
        form = UserCreationForm()
    return render(request, "register.html", {"form": form})

def index(request):
    # Простейшая сводка + ближайшие 10 записей
    stats = {
        "clients": Client.objects.count(),
        "masters": Master.objects.count(),
        "services": Service.objects.count(),
        "appointments": Appointment.objects.count(),
    }
    upcoming = Appointment.objects.filter(start_time__gte=timezone.now()).order_by("start_time")[:10]
    return render(request, "index.html", {"stats": stats, "upcoming": upcoming})

@require_POST
def appointment_toggle_attended(request, pk):
    appt = get_object_or_404(Appointment, pk=pk)
    appt.attended = not appt.attended
    appt.save(update_fields=["attended"])
    messages.success(
        request,
        "Статус явки изменён на: {}".format("пришёл" if appt.attended else "не пришёл")
    )
    return redirect("appointments_list")
# ---- Клиенты ----
class ClientListView(ListView):
    model = Client
    template_name = "core/clients_list.html"
    paginate_by = 10
    ordering = "full_name"

class AppointmentDeleteView(DeleteView):
    model = Appointment
    template_name = "core/confirm_delete.html"
    success_url = reverse_lazy("appointments_list")

class ClientCreateView(CreateView):
    model = Client
    form_class = ClientForm
    template_name = "core/clients_form.html"
    success_url = reverse_lazy("clients_list")


class ClientUpdateView(UpdateView):
    model = Client
    form_class = ClientForm
    template_name = "core/clients_form.html"
    success_url = reverse_lazy("clients_list")

class AppointmentUpdateView(UpdateView):
    model = Appointment
    form_class = AppointmentForm
    template_name = "core/appointments_form.html"
    success_url = reverse_lazy("appointments_list")

class ClientDeleteView(DeleteView):
    model = Client
    template_name = "core/confirm_delete.html"
    success_url = reverse_lazy("clients_list")

    def post(self, request, *args, **kwargs):
        try:
            return super().post(request, *args, **kwargs)
        except ProtectedError:
            messages.error(request, "Нельзя удалить клиента: у него есть записи. Сначала удалите или перенесите приёмы.")
            return redirect("clients_list")


# ---- Мастера ----
class MasterListView(ListView):
    model = Master
    template_name = "core/masters_list.html"
    paginate_by = 10
    ordering = "full_name"


class MasterCreateView(CreateView):
    model = Master
    form_class = MasterForm
    template_name = "core/masters_form.html"
    success_url = reverse_lazy("masters_list")


class MasterUpdateView(UpdateView):
    model = Master
    form_class = MasterForm
    template_name = "core/masters_form.html"
    success_url = reverse_lazy("masters_list")


class MasterDeleteView(DeleteView):
    model = Master
    template_name = "core/confirm_delete.html"
    success_url = reverse_lazy("masters_list")

    def post(self, request, *args, **kwargs):
        try:
            return super().post(request, *args, **kwargs)
        except ProtectedError:
            messages.error(request, "Нельзя удалить мастера: у него есть записи. Сначала удалите или перенесите приёмы.")
            return redirect("masters_list")


# ---- Услуги ----
class ServiceListView(ListView):
    model = Service
    template_name = "core/services_list.html"
    paginate_by = 10
    ordering = "name"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["service_form"] = ServiceForm()
        return ctx


class ServiceCreateView(CreateView):
    model = Service
    form_class = ServiceForm
    template_name = "core/services_form.html"
    success_url = reverse_lazy("services_list")


class ServiceUpdateView(UpdateView):
    model = Service
    form_class = ServiceForm
    template_name = "core/services_form.html"
    success_url = reverse_lazy("services_list")


class ServiceDeleteView(DeleteView):
    model = Service
    template_name = "core/confirm_delete.html"
    success_url = reverse_lazy("services_list")

    def post(self, request, *args, **kwargs):
        try:
            return super().post(request, *args, **kwargs)
        except ProtectedError:
            messages.error(request, "Нельзя удалить услугу: есть записи, которые её используют. Сначала удалите или измените эти приёмы.")
            return redirect("services_list")


# ---- Записи ----
class AppointmentListView(ListView):
    model = Appointment
    template_name = "core/appointments_list.html"
    paginate_by = 10
    ordering = "-start_time"


class CalendarDayView(TemplateView):
    template_name = "core/calendar_day.html"

    SLOT_MINUTES = 30
    START_HOUR = 9
    END_HOUR = 20

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)

        # Дата из query (?date=YYYY-MM-DD), иначе сегодня (локальная)
        date_str = self.request.GET.get("date")
        current_date = (
            datetime.strptime(date_str, "%Y-%m-%d").date()
            if date_str else timezone.localdate()
        )

        masters = Master.objects.all().order_by("full_name")
        master_id = self.request.GET.get("master")
        selected_master = None
        if master_id:
            selected_master = masters.filter(pk=master_id).first()
        if not selected_master and masters.exists():
            selected_master = masters.first()

        naive_start = datetime.combine(current_date, time(self.START_HOUR, 0))
        naive_end = datetime.combine(current_date, time(self.END_HOUR, 0))
        start_dt = timezone.make_aware(naive_start)
        end_dt = timezone.make_aware(naive_end)

        # Слоты времени шагом 30 минут
        slots = []
        cur = start_dt
        while cur < end_dt:
            slots.append(cur)
            cur += timedelta(minutes=self.SLOT_MINUTES)

        # Записи выбранного мастера за день
        appointments = []
        if selected_master:
            appointments = (
                Appointment.objects
                .filter(master=selected_master, start_time__date=current_date)
                .select_related("client", "service")
                .order_by("start_time")
            )

        # Карта занятости: для простоты — помечаем каждый слот, попадающий в интервал записи
        occupied = {}
        for ap in appointments:
            t = start_dt
            while t < end_dt:
                if ap.start_time <= t < ap.end_time:
                    occupied[t] = ap
                t += timedelta(minutes=self.SLOT_MINUTES)

        # Для навигации по дням
        prev_date = current_date - timedelta(days=1)
        next_date = current_date + timedelta(days=1)

        ctx.update({
            "current_date": current_date,
            "prev_date": prev_date,
            "next_date": next_date,
            "masters": masters,
            "selected_master": selected_master,
            "slots": slots,
            "occupied": occupied,
        })
        return ctx


class AppointmentCreateView(CreateView):
    model = Appointment
    form_class = AppointmentForm
    template_name = "core/appointments_form.html"
    success_url = reverse_lazy("appointments_list")

    def post(self, request, *args, **kwargs):
        # Если выбрано "+ Новый клиент", сначала создаём клиента и подставляем его id в POST,
        # чтобы форма прошла валидацию.
        client_val = request.POST.get("client")
        if client_val == "new":
            full_name = (request.POST.get("new_client_full_name") or "").strip()
            phone = (request.POST.get("new_client_phone") or "").strip()
            if not full_name:
                messages.error(request, "Укажите ФИО нового клиента.")
                return redirect("appointments_create")
            # Создать клиента
            client = Client.objects.create(full_name=full_name, phone=phone)
            # Подменить POST-данные: заменить 'client' на id нового клиента
            from django.http import QueryDict
            data = request.POST.copy()
            data["client"] = str(client.id)
            request.POST = data
        return super().post(request, *args, **kwargs)

    def get_initial(self):
        initial = super().get_initial()
        st = self.request.GET.get("start")
        m = self.request.GET.get("master")
        s = self.request.GET.get("service")

        if m and m.isdigit():
            initial["master"] = int(m)
        if s and s.isdigit():
            initial["service"] = int(s)

        if st:
            st_clean = st.replace(" ", "T")
            try:
                fmt = "%Y-%m-%dT%H:%M:%S" if len(st_clean) == 19 else "%Y-%m-%dT%H:%M"
                dt_val = datetime.strptime(st_clean, fmt)
                initial["start_time"] = dt_val.strftime("%Y-%m-%dT%H:%M")  # <— строка
            except Exception:
                pass

        return initial

    def form_valid(self, form):
        # Support inline "Новый клиент": client='new' plus fields new_client_full_name/new_client_phone
        client_id = self.request.POST.get("client")
        if client_id == "new":
            full_name = (self.request.POST.get("new_client_full_name") or "").strip()
            phone = (self.request.POST.get("new_client_phone") or "").strip()
            if full_name:
                client = Client.objects.create(full_name=full_name, phone=phone)
                form.instance.client = client
            else:
                messages.error(self.request, "Укажите ФИО нового клиента.")
                return redirect("appointments_create")
        try:
            response = super().form_valid(form)
            messages.success(self.request, "Запись создана.")
            return response
        except Exception as e:
            messages.error(self.request, str(e))
            return redirect("appointments_create")
from django.views.decorators.http import require_POST
from django.utils.decorators import method_decorator

@require_POST
def service_quick_create(request):
    form = ServiceForm(request.POST)
    if form.is_valid():
        form.save()
        messages.success(request, "Услуга добавлена.")
    else:
        err = "; ".join([f"{k}: {', '.join(v)}" for k,v in form.errors.items()])
        messages.error(request, f"Ошибка: {err or 'проверьте поля'}")
    return redirect("services_list")


class ClientListView(LoginRequiredMixin, ListView):
    model = Client
    template_name = "core/clients_list.html"
    paginate_by = 10
    ordering = "full_name"
    def get_queryset(self):
        from django.db.models import Subquery, OuterRef, Count, Max, Min, Q, F
        qs = super().get_queryset()
        now = timezone.now()
        # Подсчёт всех визитов по номеру телефона (суммарно по всем клиентам с таким номером)
        visits_by_phone_subq = (
            Appointment.objects
            .filter(client__phone=OuterRef("phone"))
            .values("client__phone")
            .annotate(c=Count("id"))
            .values("c")[:1]
        )
        return (
            qs
            .annotate(
                last_visit=Max("appointments__start_time"),
                next_visit=Min("appointments__start_time", filter=Q(appointments__start_time__gte=now)),
                visits_by_phone=Subquery(visits_by_phone_subq),
            )
            .order_by("full_name")
        )
