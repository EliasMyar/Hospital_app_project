from django.shortcuts import redirect, render
import requests
from django.conf import settings
from django.views.decorators.http import require_POST
from .decorators import token_login_required

# frontend has no models.py / DB access, so the role codes are just plain
# constants here — they mirror backend's UserProfile.DOCTOR/NURSE/PATIENT
# but are not imported from it, since there's nothing to import across
# two separate projects.
DOCTOR = 1
NURSE = 2
PATIENT = 3

def home(request):
    return render(request, 'home.html')

def synthea_data(request):
    return render(request, 'synthea_data.html')

def Overviews(request):
    return render(request, 'Overviews.html')

def ml_defenses(request):
    return render(request, 'ml_defenses.html')

def adversarial_testing(request):
    return render(request, 'adversarial_testing.html')


def login_view(request):
    error = None

    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        try:
            resp = requests.post(
                f'{settings.BACKEND_URL}/api/login/',
                json={'email': email, 'password': password},
                timeout=5,
            )
        except requests.exceptions.RequestException:
            return render(request, 'login.html', {'error': 'Unable to reach the server. Please try again.'})

        if resp.status_code == 200:
            data = resp.json()
            request.session['auth_token'] = data['token']
            request.session['hospital_role'] = data['hospital_role']

            role = data['hospital_role']
            if role == DOCTOR:
                return redirect('patients')
            elif role == NURSE:
                return redirect('patient_search_page')
            elif role == PATIENT:
                return redirect('patient_detail')
            return redirect('home')

        error = resp.json().get('error', 'Invalid credentials')

    return render(request, 'login.html', {'error': error})


@require_POST
def logout_view(request):
    token = request.session.get('auth_token')

    if token:
        try:
            requests.post(
                f'{settings.BACKEND_URL}/api/logout/',
                headers={'Authorization': f'Token {token}'},
                timeout=5,
            )
        except requests.exceptions.RequestException:
            pass

    request.session.flush()
    return redirect('login')

def signup_view(request):
    error = None
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        hospital_role = request.POST.get('hospital_role')
        if hospital_role == 'Doctor':
            hospital_role = DOCTOR
        elif hospital_role == 'Nurse':
            hospital_role = NURSE
        elif hospital_role == 'Patient':
            hospital_role = PATIENT
        else: 
            error = 'Invalid hospital role'
            return render(request, 'signup.html', {'error': error})
        try:
            resp = requests.post(
                f'{settings.BACKEND_URL}/api/signup/',
                json={
                    'username': username,
                    'email': email,
                    'password': password,
                    'hospital_role': hospital_role
                },
                timeout=5,
            )
        except requests.exceptions.RequestException:
            return render(request, 'signup.html', {'error': 'Unable to reach the server. Please try again.'})

        if resp.status_code == 200:
            data = resp.json()
            request.session['auth_token'] = data['token']
            request.session['hospital_role'] = data['hospital_role']

            role = data['hospital_role']
            if role == DOCTOR:
                return redirect('patients')
            elif role == NURSE:
                return redirect('patient_search_page')
            elif role == PATIENT:
                return redirect('patient_detail')
            return redirect('home')

        error = resp.json().get('error', 'Signup failed')

    return render(request, 'signup.html', {'error': error})

@token_login_required
def patient_data(request):
    token = request.session.get('auth_token')

    try:
        resp = requests.get(
            f'{settings.BACKEND_URL}/api/patients/',
            headers={'Authorization': f'Token {token}'},
            timeout=5,
        )
    except requests.exceptions.RequestException:
        return render(request, 'login.html', {'error': 'Unable to reach the server.'})

    if resp.status_code == 401:
        request.session.flush()  # token was invalid/expired — force a real re-login
        return redirect('login')

    return render(request, 'patients.html', {'items': resp.json()})

@token_login_required
def patient_detail(request, patient_id):
    token = request.session.get('auth_token')

    try:
        resp = requests.get(
            f'{settings.BACKEND_URL}/api/patients/{patient_id}/',
            headers={'Authorization': f'Token {token}'},
            timeout=5,
        )
    except requests.exceptions.RequestException:
            return render(request, 'login.html', {'error': 'Unable to reach the server.'})
        
    if resp.status_code == 401:
        request.session.flush()  # token was invalid/expired — force a real re-login
        return redirect('login')

    return render(request, 'patient_detail.html', {'patient_first': resp.json().get('patient_first', ''),
                                                    'patient_last': resp.json().get('patient_last', ''),
                                                    'allergies': resp.json().get('allergies', []),
                                                    'careplans': resp.json().get('careplans', []),
                                                    'conditions': resp.json().get('conditions', []),
                                                    'devices': resp.json().get('devices', []),
                                                    'imaging_studies': resp.json().get('imaging_studies', []),
                                                    'immunizations': resp.json().get('immunizations', []), 
                                                    'medications': resp.json().get('medications', []), 
                                                    'observations': resp.json().get('observations', []), 
                                                    'procedures': resp.json().get('procedures', [])
                                                    }
                        )