from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(blank=True, null=True)

    class Meta:
        permissions = [
            ('can_view_admin', 'Puede ver el panel de administración'),
        ]

    def __str__(self):
        return f'Perfil de {self.user.username}'
