import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='Patients',
            fields=[
                ('id', models.TextField(blank=True, primary_key=True, serialize=False)),
                ('birthdate', models.TextField(blank=True, null=True)),
                ('deathdate', models.TextField(blank=True, null=True)),
                ('ssn', models.TextField(blank=True, null=True)),
                ('drivers', models.TextField(blank=True, null=True)),
                ('passport', models.TextField(blank=True, null=True)),
                ('prefix', models.TextField(blank=True, null=True)),
                ('first', models.TextField(blank=True, null=True)),
                ('middle', models.TextField(blank=True, null=True)),
                ('last', models.TextField(blank=True, null=True)),
                ('suffix', models.TextField(blank=True, null=True)),
                ('maiden', models.TextField(blank=True, null=True)),
                ('marital', models.TextField(blank=True, null=True)),
                ('race', models.TextField(blank=True, null=True)),
                ('ethnicity', models.TextField(blank=True, null=True)),
                ('gender', models.TextField(blank=True, null=True)),
                ('birthplace', models.TextField(blank=True, null=True)),
                ('address', models.TextField(blank=True, null=True)),
                ('city', models.TextField(blank=True, null=True)),
                ('state', models.TextField(blank=True, null=True)),
                ('county', models.TextField(blank=True, null=True)),
                ('fips', models.TextField(blank=True, null=True)),
                ('zip', models.BigIntegerField(blank=True, null=True)),
                ('lat', models.FloatField(blank=True, null=True)),
                ('lon', models.FloatField(blank=True, null=True)),
            ],
            options={
                'db_table': 'patients',
                'managed': False,
            },
        ),
        migrations.CreateModel(
            name='Allergies',
            fields=[
                ('id', models.BigAutoField(primary_key=True, serialize=False)),
                ('start', models.TextField(blank=True, null=True)),
                ('stop', models.FloatField(blank=True, null=True)),
                ('patient', models.ForeignKey(db_column='patient', on_delete=django.db.models.deletion.CASCADE, to='backend.patients', to_field='id')),
                ('code', models.BigIntegerField(blank=True, null=True)),
                ('description', models.TextField(blank=True, null=True)),
                ('type', models.TextField(blank=True, null=True)),
                ('category', models.TextField(blank=True, null=True)),
                ('reaction1', models.FloatField(blank=True, null=True)),
                ('description1', models.TextField(blank=True, null=True)),
                ('severity1', models.TextField(blank=True, null=True)),
                ('reaction2', models.FloatField(blank=True, null=True)),
                ('description2', models.TextField(blank=True, null=True)),
                ('severity2', models.TextField(blank=True, null=True)),
            ],
            options={
                'db_table': 'allergies',
                'managed': False,
            },
        ),
        migrations.CreateModel(
            name='Careplans',
            fields=[
                ('id', models.TextField(blank=True, primary_key=True, serialize=False)),
                ('start', models.TextField(blank=True, null=True)),
                ('stop', models.TextField(blank=True, null=True)),
                ('patient', models.ForeignKey(db_column='patient', on_delete=django.db.models.deletion.CASCADE, to='backend.patients', to_field='id')),
                ('code', models.BigIntegerField(blank=True, null=True)),
                ('description', models.TextField(blank=True, null=True)),
                ('reasoncode', models.TextField(blank=True, null=True)),
                ('reasondescription', models.TextField(blank=True, null=True)),
            ],
            options={
                'db_table': 'careplans',
                'managed': False,
            },
        ),
        migrations.CreateModel(
            name='Conditions',
            fields=[
                ('id', models.BigAutoField(primary_key=True, serialize=False)),
                ('start', models.TextField(blank=True, null=True)),
                ('stop', models.TextField(blank=True, null=True)),
                ('patient', models.ForeignKey(db_column='patient', on_delete=django.db.models.deletion.CASCADE, to='backend.patients', to_field='id')),
                ('system', models.TextField(blank=True, null=True)),
                ('code', models.BigIntegerField(blank=True, null=True)),
                ('description', models.TextField(blank=True, null=True)),
            ],
            options={
                'db_table': 'conditions',
                'managed': False,
            },
        ),
        migrations.CreateModel(
            name='Devices',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('start', models.TextField(blank=True, null=True)),
                ('stop', models.TextField(blank=True, null=True)),
                ('patient', models.ForeignKey(db_column='patient', on_delete=django.db.models.deletion.CASCADE, to='backend.patients', to_field='id')),
                ('code', models.BigIntegerField(blank=True, null=True)),
                ('description', models.TextField(blank=True, null=True)),
                ('udi', models.TextField(blank=True, null=True)),
            ],
            options={
                'db_table': 'devices',
                'managed': False,
            },
        ),
        migrations.CreateModel(
            name='ImagingStudies',
            fields=[
                ('id', models.TextField(blank=True, primary_key=True, serialize=False)),
                ('date', models.TextField(blank=True, null=True)),
                ('patient', models.ForeignKey(db_column='patient', on_delete=django.db.models.deletion.CASCADE, to='backend.patients', to_field='id')),
                ('series_uid', models.TextField(blank=True, null=True)),
                ('bodysite_code', models.BigIntegerField(blank=True, null=True)),
                ('bodysite_description', models.TextField(blank=True, null=True)),
                ('modality_code', models.TextField(blank=True, null=True)),
                ('modality_description', models.TextField(blank=True, null=True)),
                ('instance_uid', models.TextField(blank=True, null=True)),
                ('sop_code', models.TextField(blank=True, null=True)),
                ('sop_description', models.TextField(blank=True, null=True)),
                ('procedure_code', models.BigIntegerField(blank=True, null=True)),
            ],
            options={
                'db_table': 'imaging_studies',
                'managed': False,
            },
        ),
        migrations.CreateModel(
            name='Immunizations',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('date', models.TextField(blank=True, null=True)),
                ('patient', models.ForeignKey(db_column='patient', on_delete=django.db.models.deletion.CASCADE, to='backend.patients', to_field='id')),
                ('code', models.BigIntegerField(blank=True, null=True)),
                ('description', models.TextField(blank=True, null=True)),
            ],
            options={
                'db_table': 'immunizations',
                'managed': False,
            },
        ),
        migrations.CreateModel(
            name='Medications',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('start', models.TextField(blank=True, null=True)),
                ('stop', models.TextField(blank=True, null=True)),
                ('patient', models.ForeignKey(db_column='patient', on_delete=django.db.models.deletion.CASCADE, to='backend.patients', to_field='id')),
                ('description', models.TextField(blank=True, null=True)),
                ('reasoncode', models.FloatField(blank=True, null=True)),
                ('reasondescription', models.TextField(blank=True, null=True)),
            ],
            options={
                'db_table': 'medications',
                'managed': False,
            },
        ),
        migrations.CreateModel(
            name='Observations',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('date', models.TextField(blank=True, null=True)),
                ('patient', models.ForeignKey(db_column='patient', on_delete=django.db.models.deletion.CASCADE, to='backend.patients', to_field='id')),
                ('category', models.TextField(blank=True, null=True)),
                ('code', models.TextField(blank=True, null=True)),
                ('description', models.TextField(blank=True, null=True)),
                ('value', models.TextField(blank=True, null=True)),
                ('units', models.TextField(blank=True, null=True)),
                ('type', models.TextField(blank=True, null=True)),
            ],
            options={
                'db_table': 'observations',
                'managed': False,
            },
        ),
        migrations.CreateModel(
            name='Procedures',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('start', models.TextField(blank=True, null=True)),
                ('stop', models.TextField(blank=True, null=True)),
                ('patient', models.ForeignKey(db_column='patient', on_delete=django.db.models.deletion.CASCADE, to='backend.patients', to_field='id')),
                ('system', models.TextField(blank=True, null=True)),
                ('code', models.BigIntegerField(blank=True, null=True)),
                ('description', models.TextField(blank=True, null=True)),
                ('reasoncode', models.TextField(blank=True, null=True)),
                ('reasondescription', models.TextField(blank=True, null=True)),
            ],
            options={
                'db_table': 'procedures',
                'managed': False,
            },
        ),
        # UserProfile is managed=True and its table already exists (under the old
        # app's default name), so this is wrapped in SeparateDatabaseAndState:
        # Django records the model in this app's state but issues no CREATE TABLE.
        migrations.SeparateDatabaseAndState(
            state_operations=[
                migrations.CreateModel(
                    name='UserProfile',
                    fields=[
                        ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                        ('hospital_role', models.IntegerField(choices=[(1, 'Doctor'), (2, 'Nurse'), (3, 'Patient')])),
                        ('user', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, to=settings.AUTH_USER_MODEL)),
                    ],
                    options={
                        # pin this to whatever the table is ACTUALLY called today
                        # (check with \dt in psql / .tables in sqlite if unsure)
                        'db_table': 'core_userprofile', 
                    },
                ),
            ],
            database_operations=[],
        ),
    ]