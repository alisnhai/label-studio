# Data migration to assign default roles to existing users

from django.db import migrations


def assign_default_roles(apps, schema_editor):
    """Assign default roles to existing organization members"""
    OrganizationMember = apps.get_model('organizations', 'OrganizationMember')
    Organization = apps.get_model('organizations', 'Organization')
    
    # Set organization creators as admins
    for org in Organization.objects.all():
        if org.created_by:
            try:
                member = OrganizationMember.objects.get(
                    user=org.created_by,
                    organization=org,
                    deleted_at__isnull=True
                )
                member.role = 'admin'
                member.save()
            except OrganizationMember.DoesNotExist:
                # Create admin membership for organization creator if it doesn't exist
                OrganizationMember.objects.create(
                    user=org.created_by,
                    organization=org,
                    role='admin'
                )
    
    # All other existing members default to 'annotator' (already set by field default)
    print(f"Assigned admin roles to organization creators")


def reverse_assign_default_roles(apps, schema_editor):
    """Reverse operation - not needed since we're just setting defaults"""
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('organizations', '0002_add_role_to_organization_member'),
    ]

    operations = [
        migrations.RunPython(assign_default_roles, reverse_assign_default_roles),
    ]