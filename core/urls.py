from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from .views import (
    AppointmentDeleteView, AppointmentUpdateView, ClientListView, ClientCreateView, ClientUpdateView, ClientDeleteView,
    MasterListView, MasterCreateView, MasterUpdateView, MasterDeleteView,
    ServiceListView, ServiceCreateView, ServiceUpdateView, ServiceDeleteView,
    AppointmentListView, AppointmentCreateView, CalendarDayView,
)

urlpatterns = [
    # Аутентификация
    path("register/", views.register, name="register"),
    path("login/", auth_views.LoginView.as_view(template_name="login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(next_page="login"), name="logout"),

    # Быстрое создание услуги
    path('services/quick-create/', views.service_quick_create, name='services_quick_create'),

    # Главная
    path("", views.index, name="index"),

    # Клиенты
    path("clients/", ClientListView.as_view(), name="clients_list"),
    path("clients/create/", ClientCreateView.as_view(), name="clients_create"),
    path("clients/<int:pk>/edit/", ClientUpdateView.as_view(), name="clients_edit"),
    path("clients/<int:pk>/delete/", ClientDeleteView.as_view(), name="clients_delete"),

    # Мастера
    path("masters/", MasterListView.as_view(), name="masters_list"),
    path("masters/create/", MasterCreateView.as_view(), name="masters_create"),
    path("masters/<int:pk>/edit/", MasterUpdateView.as_view(), name="masters_edit"),
    path("masters/<int:pk>/delete/", MasterDeleteView.as_view(), name="masters_delete"),

    # Услуги
    path("services/", ServiceListView.as_view(), name="services_list"),
    path("services/create/", ServiceCreateView.as_view(), name="services_create"),
    path("services/<int:pk>/edit/", ServiceUpdateView.as_view(), name="services_edit"),
    path("services/<int:pk>/delete/", ServiceDeleteView.as_view(), name="services_delete"),

    # Записи
    path("appointments/", AppointmentListView.as_view(), name="appointments_list"),
    path("appointments/<int:pk>/edit/", AppointmentUpdateView.as_view(), name="appointments_edit"),
    path("appointments/create/", AppointmentCreateView.as_view(), name="appointments_create"),
    path("calendar/", CalendarDayView.as_view(), name="calendar_day"),
    path("appointments/<int:pk>/delete/", AppointmentDeleteView.as_view(), name="appointments_delete"),
    path(
        "appointments/<int:pk>/toggle-attended/",
        views.appointment_toggle_attended,
        name="appointments_toggle_attended"
    ),
]
