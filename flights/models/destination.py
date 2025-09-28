from django.db import models
from django.utils.translation import gettext_lazy as _

class Destination(models.Model):
    name = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _("Destino")
        verbose_name_plural = _("Destinos")
        ordering = ["name"]

    def __str__(self):
        return self.name
