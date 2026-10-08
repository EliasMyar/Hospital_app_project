from django.urls import path 
from . import api_views 

urlpatterns = [ path('login/', api_views.api_login, name='api_login'), 
                path('logout/', api_views.api_logout, name='api_logout'),
                path('patients/', api_views.api_patients, name='api_patients'),
                path('patients/<str:patient_id>/', api_views.api_patient_detail, name='api_patient_detail'),
                path('patients_search/', api_views.api_patient_search, name='api_patient_search'),
                path('patients_header/<str:patient_id>/', api_views.api_patient_header, name='api_patient_header'),
               path('patients_list/<str:patient_id>/', api_views.api_patient_list, name='api_patient_list')
               ] 