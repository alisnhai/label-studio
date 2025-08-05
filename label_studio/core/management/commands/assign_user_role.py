"""
Management command to assign roles to users
Usage: python manage.py assign_user_role --email user@example.com --role admin --organization 1
"""
from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model
from organizations.models import Organization, OrganizationMember
from projects.models import Project, ProjectMember

User = get_user_model()


class Command(BaseCommand):
    help = 'Assign role to user in organization or project'

    def add_arguments(self, parser):
        parser.add_argument('--email', type=str, required=True, help='User email')
        parser.add_argument('--role', type=str, required=True, 
                          help='Role: admin/reviewer/annotator (org) or manager/reviewer/annotator (project)')
        parser.add_argument('--organization', type=int, help='Organization ID')
        parser.add_argument('--project', type=int, help='Project ID (for project-level roles)')

    def handle(self, *args, **options):
        email = options['email']
        role = options['role']
        org_id = options.get('organization')
        project_id = options.get('project')

        # Get user
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise CommandError(f'User with email "{email}" does not exist')

        if project_id:
            # Project-level role assignment
            try:
                project = Project.objects.get(id=project_id)
            except Project.DoesNotExist:
                raise CommandError(f'Project with ID "{project_id}" does not exist')
            
            if role not in ['manager', 'reviewer', 'annotator']:
                raise CommandError(f'Invalid project role "{role}". Must be: manager, reviewer, annotator')
            
            # Create or update project membership
            member, created = ProjectMember.objects.get_or_create(
                user=user,
                project=project,
                defaults={'role': role, 'enabled': True}
            )
            
            if not created:
                member.role = role
                member.enabled = True
                member.save()
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'Successfully assigned {role} role to {email} in project "{project.title}"'
                )
            )
            
        elif org_id:
            # Organization-level role assignment
            try:
                organization = Organization.objects.get(id=org_id)
            except Organization.DoesNotExist:
                raise CommandError(f'Organization with ID "{org_id}" does not exist')
            
            if role not in ['admin', 'reviewer', 'annotator']:
                raise CommandError(f'Invalid organization role "{role}". Must be: admin, reviewer, annotator')
            
            # Create or update organization membership
            member, created = OrganizationMember.objects.get_or_create(
                user=user,
                organization=organization,
                defaults={'role': role}
            )
            
            if not created:
                member.role = role
                member.deleted_at = None  # Reactivate if was deleted
                member.save()
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'Successfully assigned {role} role to {email} in organization "{organization.title}"'
                )
            )
            
        else:
            raise CommandError('Must specify either --organization or --project')