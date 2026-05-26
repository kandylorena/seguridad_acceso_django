from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from accounts.models import UserProfile


class Command(BaseCommand):
    help = 'Crea grupos y asigna permisos'

    def handle(self, *args, **options):
        grupo_editores, created = Group.objects.get_or_create(name='Editores')
        if created:
            self.stdout.write(self.style.SUCCESS('Grupo "Editores" creado'))
        else:
            self.stdout.write('Grupo "Editores" ya existe')

        grupo_admin, created = Group.objects.get_or_create(name='Administradores')
        if created:
            self.stdout.write(self.style.SUCCESS('Grupo "Administradores" creado'))
        else:
            self.stdout.write('Grupo "Administradores" ya existe')

        content_type = ContentType.objects.get_for_model(UserProfile)
        permiso, created = Permission.objects.get_or_create(
            codename='can_view_admin',
            defaults={
                'name': 'Puede ver el panel de administración',
                'content_type': content_type,
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS('Permiso "can_view_admin" creado'))
        else:
            self.stdout.write('Permiso "can_view_admin" ya existe')

        grupo_admin.permissions.add(permiso)
        self.stdout.write(self.style.SUCCESS(
            f'Permiso "can_view_admin" asignado al grupo "Administradores"'
        ))

        self.stdout.write(self.style.SUCCESS('Configuración de grupos completada'))
