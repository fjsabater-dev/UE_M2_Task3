from django.core.validators import MaxValueValidator
from django.db import models

class User(models.Model):
    username = models.CharField(max_length=50, unique=True)
    email = models.EmailField(max_length=50, unique=True) # Also checks the email format
    age = models.PositiveSmallIntegerField(validators=[MaxValueValidator(120)])

    class Meta:
        db_table = "users" # Default would be users_user
        ordering = ["id"]

    def __str__(self):
        return self.username

class Preference(models.Model):
    class Type(models.TextChoices): # Allowed values for the type field
        STREAMER = "streamer"
        GAME = "game"

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="preferences")
    type = models.CharField(max_length=10, choices=Type.choices)
    name = models.CharField(max_length=100)

    class Meta:
        db_table = "preferences"
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(fields=["user", "type", "name"], name="unique_user_preference"),
        ]

    def __str__(self):
        return f"{self.type}: {self.name}"
