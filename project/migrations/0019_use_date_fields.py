from django.db import migrations, models
from django.utils import timezone


DATE_FIELDS = (
    ("Profile", "join_date"),
    ("FriendGroup", "creation_date"),
    ("FriendGroupMember", "join_date"),
    ("Answer", "answer_date"),
)


def preserve_calendar_dates(apps, schema_editor):
    """Store date-only values before changing SQLite's column types."""
    connection = schema_editor.connection
    quote = connection.ops.quote_name
    for model_name, field_name in DATE_FIELDS:
        model = apps.get_model("project", model_name)
        table = quote(model._meta.db_table)
        column = quote(model._meta.get_field(field_name).column)
        pk_column = quote(model._meta.pk.column)
        rows = model.objects.using(connection.alias).values_list("pk", field_name)
        with connection.cursor() as cursor:
            for pk, value in rows.iterator():
                if timezone.is_aware(value):
                    value = timezone.localtime(value, timezone.get_default_timezone())
                cursor.execute(
                    f"UPDATE {table} SET {column} = %s WHERE {pk_column} = %s",
                    [value.date().isoformat(), pk],
                )


class Migration(migrations.Migration):
    dependencies = [
        ("project", "0018_remove_profile_num_questions_answered"),
    ]

    operations = [
        migrations.RunPython(preserve_calendar_dates, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="profile", name="join_date", field=models.DateField(auto_now_add=True),
        ),
        migrations.AlterField(
            model_name="friendgroup", name="creation_date", field=models.DateField(auto_now_add=True),
        ),
        migrations.AlterField(
            model_name="friendgroupmember", name="join_date", field=models.DateField(auto_now_add=True),
        ),
        migrations.AlterField(
            model_name="answer", name="answer_date", field=models.DateField(auto_now_add=True),
        ),
    ]
