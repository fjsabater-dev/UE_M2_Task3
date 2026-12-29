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
