# Generated migration for adding role field to OrganizationMember

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('organizations', '0001_squashed_0008_auto_20201005_1552'),
    ]

    operations = [
        migrations.AddField(
            model_name='organizationmember',
            name='role',
            field=models.CharField(
                choices=[
                    ('admin', 'Administrator'),
                    ('reviewer', 'Reviewer'),
                    ('annotator', 'Annotator')
                ],
                default='annotator',
                help_text='User role within the organization',
                max_length=20
            ),
        ),
    ]