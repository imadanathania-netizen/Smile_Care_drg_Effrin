from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("administrator", "0003_alter_jadwaldokter_options_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="user",
            name="tanggal_lahir",
            field=models.DateField(
                blank=True,
                null=True,
                verbose_name="Tanggal lahir",
            ),
        ),
        migrations.AddField(
            model_name="user",
            name="jenis_kelamin",
            field=models.CharField(
                blank=True,
                choices=[
                    ("LAKI_LAKI", "Laki-laki"),
                    ("PEREMPUAN", "Perempuan"),
                ],
                max_length=20,
                verbose_name="Jenis kelamin",
            ),
        ),
    ]
