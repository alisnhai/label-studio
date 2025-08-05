"""
Management command to list user roles
Usage: python manage.py list_user_roles --email user@example.com
"""
from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model
from organizations.models import OrganizationMember
from projects.models import ProjectMember

User = get_user_model()


class Command(BaseCommand):
    help = 'List user roles in organizations and projects'

    def add_arguments(self, parser):
        parser.add_argument('--email', type=str, help='User email (optional, shows all users if not specified)')
        parser.add_argument('--organization', type=int, help='Filter by organization ID')

    def handle(self, *args, **options):
        email = options.get('email')
        org_id = options.get('organization')

        if email:
            # Show roles for specific user
            try:
                user = User.objects.get(email=email)
                self.show_user_roles(user, org_id)
            except User.DoesNotExist:
                raise CommandError(f'User with email "{email}" does not exist')
        else:
            # Show all users and their roles
            users = User.objects.all()
            for user in users:
                self.show_user_roles(user, org_id)
                self.stdout.write('')  # Empty line between users

    def show_user_roles(self, user, org_id_filter=None):
        self.stdout.write(f"\n{self.style.HTTP_INFO(f'User: {user.email} ({user.get_full_name()})')}")
        
        # Organization roles
        org_memberships = OrganizationMember.objects.filter(
            user=user, 
            deleted_at__isnull=True
        )
        
        if org_id_filter:
            org_memberships = org_memberships.filter(organization_id=org_id_filter)
        
        if org_memberships.exists():
            self.stdout.write("  Organization Roles:")
            for membership in org_memberships:
                role_color = self.style.SUCCESS if membership.role == 'admin' else self.style.WARNING
                self.stdout.write(f"    - {membership.organization.title}: {role_color(membership.role.title())}")
        else:
            self.stdout.write("  No organization memberships")

        # Project roles
        project_memberships = ProjectMember.objects.filter(
            user=user,
            enabled=True
        ).select_related('project', 'project__organization')
        
        if org_id_filter:
            project_memberships = project_memberships.filter(project__organization_id=org_id_filter)
        
        if project_memberships.exists():
            self.stdout.write("  Project Roles:")
            for membership in project_memberships:
                role_color = self.get_role_color(membership.role)
                self.stdout.write(
                    f"    - {membership.project.title} ({membership.project.organization.title}): "
                    f"{role_color(membership.role.title())}"
                )
        else:
            self.stdout.write("  No project memberships")

    def get_role_color(self, role):
        color_map = {
            'admin': self.style.SUCCESS,
            'manager': self.style.SUCCESS,
            'reviewer': self.style.WARNING,
            'annotator': self.style.HTTP_INFO,
        }
        return color_map.get(role, self.style.HTTP_INFO)