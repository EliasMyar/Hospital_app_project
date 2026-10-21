from django.urls import path 
from . import api_views 

urlpatterns = [ path('login/', api_views.api_login, name='api_login'), 
                path('logout/', api_views.api_logout, name='api_logout'),
                path('patients/', api_views.api_patients, name='api_patients'),
                path('patients_search/', api_views.api_patient_search, name='api_patient_search'),
                path('patient/me/', api_views.api_patient_me, name = 'api_patient_me'), # patient can’t change a URL to view someone else’s record (ISO 27799 14.1.1.2 & GDPR Art. 15)
                path('patient/me/record/', api_views.api_patient_record_me, name='api_patient_record_me'),

                # adding records for a specific patient
                path('patients_record/<str:patient_id>/', api_views.api_patient_record, name='api_patient_record'),
                path('patients_allergies/<str:patient_id>/', api_views.api_patient_allergies, name='api_patient_allergies'),
                path('patients_careplans/<str:patient_id>/', api_views.api_patient_careplans, name='api_patient_careplans'),
                path('patients_conditions/<str:patient_id>/', api_views.api_patient_conditions, name='api_patient_conditions'),
                path('patients_devices/<str:patient_id>/', api_views.api_patient_devices, name='api_patient_devices'),
                path('patients_imaging_studies/<str:patient_id>/', api_views.api_patient_imaging_studies, name='api_patient_imaging_studies'),
                path('patients_immunizations/<str:patient_id>/', api_views.api_patient_immunizations, name='api_patient_immunizations'),
                path('patients_medications/<str:patient_id>/', api_views.api_patient_medications, name='api_patient_medications'),
                path('patients_observations/<str:patient_id>/', api_views.api_patient_observations, name='api_patient_observations'),
                path('patients_procedures/<str:patient_id>/', api_views.api_patient_procedures, name='api_patient_procedures'),
               ] 