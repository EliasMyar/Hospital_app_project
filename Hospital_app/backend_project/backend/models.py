# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models
from django.contrib.auth.models import User
import secrets
from datetime import timedelta 
from django.utils import timezone
from django.conf import settings 

def generate_token_key():
    return secrets.token_hex(20)

class AuthToken(models.Model):
    key = models.CharField(max_length=40, unique=True, default=generate_token_key)
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    created = models.DateTimeField(auto_now_add=True)

    def is_expired(self): 
        lifetime = timedelta(seconds=settings.AUTH_TOKEN_LIFETIME_SECONDS) 
        return timezone.now() > self.created + lifetime  # returns True if the token is expired, False otherwise

class Patients(models.Model):
    id = models.TextField(blank=False, null=False, unique=True, primary_key=True)
    birthdate = models.TextField(blank=True, null=True)
    deathdate = models.TextField(blank=True, null=True)
    ssn = models.TextField(blank=True, null=True)
    drivers = models.TextField(blank=True, null=True)
    passport = models.TextField(blank=True, null=True)
    prefix = models.TextField(blank=True, null=True)
    first = models.TextField(blank=True, null=True)
    middle = models.TextField(blank=True, null=True)
    last = models.TextField(blank=True, null=True)
    suffix = models.TextField(blank=True, null=True)
    maiden = models.TextField(blank=True, null=True)
    marital = models.TextField(blank=True, null=True)
    race = models.TextField(blank=True, null=True)
    ethnicity = models.TextField(blank=True, null=True)
    gender = models.TextField(blank=True, null=True)
    birthplace = models.TextField(blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    city = models.TextField(blank=True, null=True)
    state = models.TextField(blank=True, null=True)
    county = models.TextField(blank=True, null=True)
    fips = models.TextField(blank=True, null=True)
    zip = models.BigIntegerField(blank=True, null=True)
    lat = models.FloatField(blank=True, null=True)
    lon = models.FloatField(blank=True, null=True)

    # A string method to display names in the admin search for patients account creation
    def __str__(self):
        name = f"{self.first or ''} {self.last or ''}".strip() or 'Unnamed patient'
        return f"{name} ({self.birthdate})"
    
    class Meta:
        managed = False
        db_table = 'patients'

class Allergies(models.Model):
    id = models.BigAutoField(primary_key=True)
    start = models.TextField(blank=True, null=True)
    stop = models.FloatField(blank=True, null=True)
    patient = models.ForeignKey(Patients, on_delete=models.CASCADE, db_column='patient', to_field='id')
    code = models.BigIntegerField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    type = models.TextField(blank=True, null=True)
    category = models.TextField(blank=True, null=True)
    reaction1 = models.FloatField(blank=True, null=True)
    description1 = models.TextField(blank=True, null=True)
    severity1 = models.TextField(blank=True, null=True)
    reaction2 = models.FloatField(blank=True, null=True)
    description2 = models.TextField(blank=True, null=True)
    severity2 = models.TextField(blank=True, null=True)
   
    class Meta:
        managed = False
        db_table = 'allergies'


class Careplans(models.Model):
    id = models.TextField(blank=True, null=False, primary_key=True)
    start = models.TextField(blank=True, null=True)
    stop = models.TextField(blank=True, null=True)
    patient = models.ForeignKey(Patients, on_delete=models.CASCADE, db_column='patient', to_field='id')
    code = models.BigIntegerField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    reasoncode = models.TextField(blank=True, null=True)
    reasondescription = models.TextField(blank=True, null=True)
    
    class Meta:
        managed = False
        db_table = 'careplans'


class Conditions(models.Model):
    id = models.BigAutoField(primary_key=True)
    start = models.TextField(blank=True, null=True)
    stop = models.TextField(blank=True, null=True)
    patient = models.ForeignKey(Patients, on_delete=models.CASCADE, db_column='patient', to_field='id')
    system = models.TextField(blank=True, null=True)
    code = models.BigIntegerField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    
    class Meta:
        managed = False
        db_table = 'conditions'


class Devices(models.Model):
    start = models.TextField(blank=True, null=True)
    stop = models.TextField(blank=True, null=True)
    patient = models.ForeignKey(Patients, on_delete=models.CASCADE, db_column='patient', to_field='id')
    code = models.BigIntegerField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    udi = models.TextField(blank=True, null=True)
    
    class Meta:
        managed = False
        db_table = 'devices'


class ImagingStudies(models.Model):
    id = models.TextField(blank=True, null=False, primary_key=True)
    date = models.TextField(blank=True, null=True)
    patient = models.ForeignKey(Patients, on_delete=models.CASCADE, db_column='patient', to_field='id')
    series_uid = models.TextField(blank=True, null=True)
    bodysite_code = models.BigIntegerField(blank=True, null=True)
    bodysite_description = models.TextField(blank=True, null=True)
    modality_code = models.TextField(blank=True, null=True)
    modality_description = models.TextField(blank=True, null=True)
    instance_uid = models.TextField(blank=True, null=True)
    sop_code = models.TextField(blank=True, null=True)
    sop_description = models.TextField(blank=True, null=True)
    procedure_code = models.BigIntegerField(blank=True, null=True)
    
    class Meta:
        managed = False
        db_table = 'imaging_studies'


class Immunizations(models.Model):
    date = models.TextField(blank=True, null=True)
    patient = models.ForeignKey(Patients, on_delete=models.CASCADE, db_column='patient', to_field='id')
    code = models.BigIntegerField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    
    class Meta:
        managed = False
        db_table = 'immunizations'


class Medications(models.Model):
    start = models.TextField(blank=True, null=True)
    stop = models.TextField(blank=True, null=True)
    patient = models.ForeignKey(Patients, on_delete=models.CASCADE, db_column='patient', to_field='id')
    description = models.TextField(blank=True, null=True)
    reasoncode = models.FloatField(blank=True, null=True)
    reasondescription = models.TextField(blank=True, null=True)
    
    class Meta:
        managed = False
        db_table = 'medications'


class Observations(models.Model):
    date = models.TextField(blank=True, null=True)
    patient = models.ForeignKey(Patients, on_delete=models.CASCADE, db_column='patient', to_field='id')
    category = models.TextField(blank=True, null=True)
    code = models.TextField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    value = models.TextField(blank=True, null=True)
    units = models.TextField(blank=True, null=True)
    type = models.TextField(blank=True, null=True)
   
    class Meta:
        managed = False
        db_table = 'observations'


class Procedures(models.Model):
    start = models.TextField(blank=True, null=True)
    stop = models.TextField(blank=True, null=True)
    patient = models.ForeignKey(Patients, on_delete=models.CASCADE, db_column='patient', to_field='id')
    system = models.TextField(blank=True, null=True)
    code = models.BigIntegerField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    reasoncode = models.TextField(blank=True, null=True)
    reasondescription = models.TextField(blank=True, null=True)
    
    class Meta:
        managed = False
        db_table = 'procedures'

class UserProfile(models.Model):

    DOCTOR = 1
    NURSE = 2 
    PATIENT = 3

    ROLE_CHOICES = [
        (DOCTOR, 'Doctor'),
        (NURSE, 'Nurse'),
        (PATIENT, 'Patient'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    hospital_role = models.IntegerField(choices=ROLE_CHOICES)
    patient = models.OneToOneField(Patients, to_field='id' ,null=True, blank=True, on_delete=models.SET_NULL)

    def __str__(self):
        return self.user.username

    # Checks if the patient records are linked to patient accounts
    def clean(self):
        from django.core.exceptions import ValidationError
        if self.hospital_role == self.PATIENT and self.patient is None:
            raise ValidationError('A Patient account must be linked to a patient record.')
        if self.hospital_role != self.PATIENT and self.patient is not None:
            raise ValidationError('Only Patient accounts can be linked to a patient record.')