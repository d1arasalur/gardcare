from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from accounts.models import UserProfile


class Command(BaseCommand):
    help = 'Create UserProfile for any user that does not have one (e.g. superuser)'

    def handle(self, *args, **options):
        created = 0
        for user in User.objects.all():
            _, was_created = UserProfile.objects.get_or_create(user=user)
            if was_created:
                created += 1
                self.stdout.write(f'  Created profile for: {user.username}')
        self.stdout.write(self.style.SUCCESS(f'Done! {created} profile(s) created.'))