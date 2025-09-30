from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError
from datetime import timedelta


class TimeStamped(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Client(TimeStamped):
    full_name = models.CharField("ФИО", max_length=200)
    phone = models.CharField("Телефон", max_length=32, blank=True)
    notes = models.TextField("Заметки", blank=True)

    def __str__(self):
        return self.full_name


class Master(TimeStamped):
    full_name = models.CharField("ФИО", max_length=200)
    specialty = models.CharField("Специализация", max_length=120, blank=True)

    def __str__(self):
        return self.full_name


class Service(TimeStamped):
    name = models.CharField("Название услуги", max_length=150)
    duration_min = models.PositiveIntegerField("Длительность (мин)", default=60)
    price = models.DecimalField("Цена", max_digits=10, decimal_places=2, default=0)
    masters = models.ManyToManyField(
        Master,
        related_name="services",
        verbose_name="Мастера, предоставляющие услугу"
    )
    def __str__(self):
        return "{} ({} мин) {:.2f} руб.".format(self.name, self.duration_min, self.price)
    
        # return f"{self.name} ({self.duration_min} мин)"
        


class Appointment(TimeStamped):
    client = models.ForeignKey(Client, on_delete=models.PROTECT, related_name="appointments", verbose_name="Клиент")
    master = models.ForeignKey(Master, on_delete=models.PROTECT, related_name="appointments", verbose_name="Мастер")
    service = models.ForeignKey(Service, on_delete=models.PROTECT, related_name="appointments", verbose_name="Услуга")

    start_time = models.DateTimeField("Начало", default=timezone.now)
    end_time = models.DateTimeField("Окончание", editable=False)

    comment = models.CharField("Комментарий", max_length=255, blank=True)
    attended = models.BooleanField("Клиент пришёл", default=False)

    class Meta:
        ordering = ["-start_time"]
        indexes = [
            models.Index(fields=["master", "start_time"]),
            models.Index(fields=["start_time", "end_time"]),
        ]
        verbose_name = "Запись"
        verbose_name_plural = "Записи"

    def __str__(self):
        return f"{self.start_time:%Y-%m-%d %H:%M} • {self.client} → {self.master} • {self.service}"

    def _calc_end(self):
        minutes = self.service.duration_min if self.service_id else 60
        return self.start_time + timedelta(minutes=minutes)

    def clean(self):
        """Проверяем пересечение записей у мастера."""
        # вычислим end_time на лету (еще до save)
        end = self._calc_end()

        # Поиск пересечений: (existing.start < new.end) and (existing.end > new.start)
        qs = Appointment.objects.filter(master=self.master, start_time__lt=end, end_time__gt=self.start_time)
        if self.pk:
            qs = qs.exclude(pk=self.pk)
        if qs.exists():
            raise ValidationError("У мастера уже есть запись в это время.")

    def save(self, *args, **kwargs):
        # Перед сохранением считаем окончание
        self.end_time = self._calc_end()
        self.full_clean()  # чтобы clean() вызывался и в админке, и из кода
        return super().save(*args, **kwargs)
