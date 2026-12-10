from django.db import migrations, models
import project.models


class Migration(migrations.Migration):
    dependencies = [
        ("project", "0014_alter_friendgroup_invite_code"),
    ]

    operations = [
        migrations.RemoveField(
            model_name="friendgroupmember",
            name="is_admin",
        ),
        migrations.AlterField(
            model_name="friendgroup",
            name="invite_code",
            field=models.CharField(default=project.models.generate_invite_code, max_length=8),
        ),
    ]
