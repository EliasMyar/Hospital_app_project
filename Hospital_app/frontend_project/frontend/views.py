from django.shortcuts import redirect, render
import requests
from django.conf import settings
from django.views.decorators.http import require_POST
from .decorators import token_login_required
from django.http import JsonResponse, request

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
                return redirect('patient_search')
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
@token_login_required
def patient_search(request):
    query = request.GET.get('q', '').strip()
    results = []
    error = None

    if query:
            token = request.session.get('auth_token')
            try:
                resp = requests.get(
                    f'{settings.BACKEND_URL}/api/patients_search/',
                    params={'q': query},
                    headers={'Authorization': f'Token {token}'},
                    timeout=5,
                )
                if resp.status_code == 200:
                    results = resp.json().get('results', [])
                elif resp.status_code == 401:
                    request.session.flush()
                    return redirect('login')
                elif resp.status_code == 403:
                    error = 'You do not have permission to search patients.'
            except requests.exceptions.RequestException:
                error = 'Unable to reach the server. Please try again.'

    return render(request, 'patient_search.html', {
            'query': query,
            'results': results,
            'error': error,
        })

@token_login_required
def patient_header(request, patient_id):
    token = request.session.get('auth_token')    
    try:
        resp = requests.get(
            f'{settings.BACKEND_URL}/api/patients_header/{patient_id}/',
            headers={'Authorization': f'Token {token}'},
            timeout=5,
        )
    except requests.exceptions.RequestException:
                return render(request, 'login.html', {'error': 'Unable to reach the server.'})

    if resp.status_code == 401:
        request.session.flush()  # token was invalid/expired — force a real re-login
        return redirect('login')
    
            
    return render(request, 'patient_header.html', {'patient_first': resp.json().get('first', ''),
                                                    'patient_last': resp.json().get('last', ''),
                                                    'patient_id': resp.json().get('patient_id', '')})
@token_login_required
def patient_list(request, patient_id):
    token = request.session.get('auth_token')
    
    try:
        resp = requests.get(
            f'{settings.BACKEND_URL}/api/patients_list/{patient_id}/',
            headers={'Authorization': f'Token {token}'},
            timeout=5,
        )
    except requests.exceptions.RequestException:
        return render(request, 'login.html', {'error': 'Unable to reach the server.'})

    if resp.status_code == 401:
        request.session.flush()
        return redirect('login')

    return render(request, 'patient_list.html', {'patient_id': patient_id,
                                                'patient_first': resp.json().get('patient_first', ''),
                                                'patient_last': resp.json().get('patient_last', ''),
                                                'patient_id': resp.json().get('patient_id', ''),
                                                'allergies': resp.json().get('allergies', [ 'start', 'stop']),
                                                'careplans': resp.json().get('careplans', ['start', 'stop']),
                                                'conditions': resp.json().get('conditions', ['start', 'stop']),
                                                'devices': resp.json().get('devices', ['start', 'stop']),
                                                'imaging_studies': resp.json().get('imaging_studies', ['date']),
                                                'immunizations': resp.json().get('immunizations', ['date']), 
                                                'medications': resp.json().get('medications', ['start', 'stop']), 
                                                'observations': resp.json().get('observations', ['date']), 
                                                'procedures': resp.json().get('procedures', ['start', 'stop'])
                                                })
