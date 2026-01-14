from django.db import models


class Usuario(models.Model):
    nome = models.CharField(max_length=50)
    email = models.EmailField(max_length=80)

    def __str__(self):
        return self.nome
