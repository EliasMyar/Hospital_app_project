"""
URL configuration for frontend_project project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.urls import path
import frontend.views as views

urlpatterns = [
        path('', views.home, name='home'),                    # Browsing to http://127.0.0.1:8000/ runs 'home'
        path('dataSelection/', views.synthea_data, name='synthea_data'), # Browsing to http://127.0.0.1:8000/dataSelection/ runs 'synthea_data'
        path('overview/', views.Overviews, name='overviews'), # Browsing to http://127.0.0.1:8000/overview/ runs 'overviews'
        path('ml-defenses/', views.ml_defenses, name='ml_defenses'), # Browsing to http://127.0.0.1:8000/ml_defenses/ runs 'ml_defenses'
        path('adversarial-testing/', views.adversarial_testing, name='adversarial_testing'), # Browsing to http://127.0.0.1:8000/adversarial-testing/ runs 'adversarial_testing'
        path('login/', views.login_view, name='login'), # Browsing to http://127.0.0.1:8000/login/ runs 'login'
        path('patients/', views.patient_data, name='patients'), # Browsing to http://127.0.0.1:8000/patients/ runs 'patients'
        path('logout/', views.logout_view, name='logout'), # Browsing to http://127.0.0.1:8000/logout/ runs 'logout'
        path('patient_search/', views.patient_search, name='patient_search'),
     
        # Doctor
        path('patient_record_extra/<str:patient_id>/', views.patient_record_extra, name='patient_record_extra'),
        
        # Nurse 
        path('patient_record/<str:patient_id>/', views.patient_record, name='patient_record'),

        # Patient
        path('patient/me/', views.patient_me, name='patient_me'),
        path('patient/record/me', views.patient_record_me, name='patient_record_me'),
                
        # View Records
        path('patient_allergies/<str:patient_id>/', views.patient_allergies, name='patient_allergies'),
        path('patient_careplans/<str:patient_id>/', views.patient_careplans, name='patient_careplans'),
        path('patient_conditions/<str:patient_id>/', views.patient_conditions, name='patient_conditions'),
        path('patient_devices/<str:patient_id>/', views.patient_devices, name='patient_devices'),
        path('patient_imaging_studies/<str:patient_id>/', views.patient_imaging_studies, name='patient_imaging_studies'),
        path('patient_immunizations/<str:patient_id>/', views.patient_immunizations, name='patient_immunizations'),
        path('patient_medications/<str:patient_id>/', views.patient_medications, name='patient_medications'),
        path('patient_observations/<str:patient_id>/', views.patient_observations, name='patient_observations'),
        path('patient_procedures/<str:patient_id>/', views.patient_procedures, name='patient_procedures'),
]

