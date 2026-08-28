from django.core.management.base import BaseCommand
from django.utils.translation import gettext_lazy as _

from accounts.roles import SEEDED_GROUP_NAMES, ensure_default_role_groups


class Command(BaseCommand):
    """Seed default role Groups (Admins, Instructors, Employees, Students)."""

    help = _('Seed default role groups and permissions')

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help=_('Delete and recreate seeded groups before seeding'),
        )

    def handle(self, *args, **options):
        for line in ensure_default_role_groups(reset=options['reset']):
            if 'not found' in line.lower():
                self.stdout.write(self.style.WARNING(line))
            elif line.startswith('Configured') or line.startswith('Created'):
                self.stdout.write(self.style.SUCCESS(line))
            else:
                self.stdout.write(line)

        self.stdout.write(
            self.style.SUCCESS(
                f'Done. Seeded groups: {", ".join(SEEDED_GROUP_NAMES)}. '
                'Create more under Auth → Groups.'
            )
        )
