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
        path('patient/<str:patient_id>/', views.patient_detail, name='patient_detail'), # Browsing to http://127.0.0.1:8000/patient-detail/ runs 'patient_detail'
        path('patient_search/', views.patient_search, name='patient_search'),
        path('patient_header/<str:patient_id>/', views.patient_header, name='patient_header'), # Browsing to http://
        path('patient_list/<str:patient_id>/', views.patient_list, name='patient_list'),
]

