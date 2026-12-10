from django.db import migrations, models
import project.models


def replace_duplicate_codes(apps, schema_editor):
    """Preserve existing codes unless two groups share the same code."""
    FriendGroup = apps.get_model("project", "FriendGroup")
    groups = FriendGroup.objects.using(schema_editor.connection.alias)
    reserved = set(groups.values_list("invite_code", flat=True))
    seen = set()
    for group in groups.order_by("pk").iterator():
        if group.invite_code in seen:
            code = project.models.generate_invite_code()
            while code in reserved:
                code = project.models.generate_invite_code()
            groups.filter(pk=group.pk).update(invite_code=code)
            reserved.add(code)
        seen.add(group.invite_code)


class Migration(migrations.Migration):
    dependencies = [
        ("project", "0015_remove_friendgroupmember_is_admin"),
    ]

    operations = [
        migrations.RunPython(replace_duplicate_codes, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="friendgroup", name="invite_code",
            field=models.CharField(
                default=project.models.generate_invite_code, max_length=8, unique=True,
            ),
        ),
    ]
