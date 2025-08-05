# Generated migration for adding role field to ProjectMember

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('projects', '0001_squashed_0056_auto_20220310_0744'),
    ]

    operations = [
        migrations.AddField(
            model_name='projectmember',
            name='role',
            field=models.CharField(
                choices=[
                    ('manager', 'Project Manager'),
                    ('reviewer', 'Reviewer'),
                    ('annotator', 'Annotator')
                ],
                default='annotator',
                help_text='User role within this specific project',
                max_length=20
            ),
        ),
        migrations.AlterUniqueTogether(
            name='projectmember',
            unique_together={('user', 'project')},
        ),
        migrations.AddIndex(
            model_name='projectmember',
            index=models.Index(fields=['user', 'project'], name='projects_pr_user_id_0e5b77_idx'),
        ),
        migrations.AddIndex(
            model_name='projectmember',
            index=models.Index(fields=['role'], name='projects_pr_role_f8b8f3_idx'),
        ),
    ]