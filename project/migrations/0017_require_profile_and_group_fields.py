from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("project", "0016_unique_friendgroup_invite_code"),
    ]

    operations = [
        migrations.AlterField(
            model_name="profile", name="username", field=models.TextField(blank=False),
        ),
        migrations.AlterField(
            model_name="profile", name="display_name", field=models.TextField(blank=False),
        ),
        migrations.AlterField(
            model_name="profile", name="profile_image", field=models.ImageField(blank=False),
        ),
        migrations.AlterField(
            model_name="friendgroup", name="name", field=models.TextField(blank=False),
        ),
        migrations.AlterField(
            model_name="friendgroup", name="group_image", field=models.ImageField(blank=False),
        ),
    ]
