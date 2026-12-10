from django.db import migrations, models


def assign_day_numbers(apps, schema_editor):
    Question = apps.get_model("project", "Question")
    database = schema_editor.connection.alias

    questions = Question.objects.using(database).order_by(
        "unlock_date", "pk"
    )

    for number, question in enumerate(questions, start=1):
        question.day_number = number
        question.save(using=database, update_fields=["day_number"])


class Migration(migrations.Migration):

    dependencies = [
        ("project", "0010_alter_friendgroup_invite_code"),
    ]

    operations = [
        # First add an empty column without a shared default.
        migrations.AddField(
            model_name="question",
            name="day_number",
            field=models.PositiveIntegerField(null=True),
        ),

        # Give existing questions distinct numbers in date order.
        migrations.RunPython(assign_day_numbers),

        # Now require a unique, non-null number.
        migrations.AlterField(
            model_name="question",
            name="day_number",
            field=models.PositiveIntegerField(unique=True),
        ),

        # Remove dates only after using them to establish the order.
        migrations.RemoveField(
            model_name="question",
            name="unlock_date",
        ),
    ]