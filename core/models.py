from django.contrib.auth.models import User
from django.db import models


# Notre modèle d'utilisateur
class BookUser(models.Model):
    # Le modèle User built-in for authentification
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    is_company = models.BooleanField(default=False)

    # On n'hérite pas du modèle en le super-chargeant:
    # On créerait un super objet avec plein de rôle
    #
    # Là, il y a le Django User pour gérer l'authentification
    # Et noter BookUser pour gérer toutes les informations qu'on veut
    # enregistrer sur l'utilisateur

    @property
    def name(self):
        return self.user.username

    @property
    def email(self):
        return self.user.email


PROVIDER_CHOICES = [
    ("mk2", "MK2"),
    ("ugc", "UGC"),
    ("gaumont", "Gaumont"),
]


class Theater(models.Model):
    name = models.CharField(max_length=255)
    address = models.CharField(max_length=255)
    owner = models.ForeignKey(BookUser, on_delete=models.CASCADE)
    provider = models.CharField(max_length=50, choices=PROVIDER_CHOICES, default="mk2")


class Session(models.Model):
    movie_name = models.CharField(max_length=255)
    date = models.CharField(max_length=50)
    theater = models.ForeignKey(Theater, on_delete=models.CASCADE)


class Booking(models.Model):
    user = models.ForeignKey(BookUser, on_delete=models.CASCADE)
    session = models.ForeignKey(Session, on_delete=models.CASCADE)

