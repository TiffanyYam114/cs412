from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("project", "0017_require_profile_and_group_fields"),
    ]

    operations = [
        migrations.RemoveField(
            model_name="profile", name="num_questions_answered",
        ),
    ]
