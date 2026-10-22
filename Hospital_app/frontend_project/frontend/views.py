from django.shortcuts import redirect, render
from django.template import context
import requests
from django.conf import settings
from django.views.decorators.http import require_POST
from .decorators import token_login_required
# from django.http import JsonResponse, request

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
                return redirect('patient_me')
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

    query = request.GET.get('q', '').strip()
    results = []
    error = None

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
    if resp.status_code == 200:
        patients = resp.json().get('patients', [])

    if query:
        try:
            resp_q = requests.get(
                f'{settings.BACKEND_URL}/api/patients_search/',
                params={'q': query},
                headers={'Authorization': f'Token {token}'},
                timeout=5,
            )
            if resp_q.status_code == 200:
                results = resp_q.json().get('results', [])
            elif resp_q.status_code == 401:
                request.session.flush()
                return redirect('login')
            elif resp_q.status_code == 403:
                error = 'You do not have permission to search patients.'
        except requests.exceptions.RequestException:
            error = 'Unable to reach the server. Please try again.'


    return render(request, 'patients.html', {'items': patients,
                                             'results': results,
                                             'error': error,
                                             'query': query})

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

# Nurse
@token_login_required
def patient_record(request, patient_id):
   
    token = request.session.get('auth_token')

    try:
        resp = requests.get(
            f'{settings.BACKEND_URL}/api/patients_record/{patient_id}/',               
            headers={'Authorization': f'Token {token}'},
            timeout=5,
        )
        if resp.status_code == 401:
            request.session.flush()
            return redirect('login')
    except requests.exceptions.RequestException:
        return render(request, 'login.html', {'error': 'Unable to reach the server.'})

    return render(request, 'patient_record.html', {'patient_id': patient_id,
                                                    'patient_first': resp.json().get('first'),
                                                    'patient_last': resp.json().get('last'),
                                                    'allergies' : resp.json().get('allergies'),
                                                    'devices' : resp.json().get('devices'),                                                   
                                                    'immunizations' : resp.json().get('immunizations'),
                                                    'medications' : resp.json().get('medications'),
                                                    })


# Doctor
@token_login_required
def patient_record_extra(request, patient_id):
   
    token = request.session.get('auth_token')

    try:
        resp = requests.get(
            f'{settings.BACKEND_URL}/api/patients_record/{patient_id}/',               
            headers={'Authorization': f'Token {token}'},
            timeout=5,
        )
        if resp.status_code == 401:
            request.session.flush()
            return redirect('login')
    except requests.exceptions.RequestException:
        return render(request, 'login.html', {'error': 'Unable to reach the server.'})

    return render(request, 'patient_record_extra.html', {'patient_id': patient_id,
                                                    'patient_first': resp.json().get('patient_first', ''),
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
                                                    })

###### View records for a specific patient - Doctors & Nurses ###########################################

@token_login_required
def patient_allergies(request, patient_id):
    token = request.session.get('auth_token')

    try:
        resp = requests.get(
            f'{settings.BACKEND_URL}/api/patients_allergies/{patient_id}/',               
            headers={'Authorization': f'Token {token}'},
            timeout=5,
        )
        if resp.status_code != 200:
            request.session.flush()
            return redirect('login')
    except requests.exceptions.RequestException:
        return render(request, 'login.html', {'error': 'Unable to reach the server.'})

    
    return render(request, 'add_record/allergies.html',{'patient_id': patient_id,
                                                        'patient_first': resp.json().get('first', ''),
                                                        'patient_last': resp.json().get('last', ''),
                                                        'allergies': resp.json().get('allergies', []),})

@token_login_required
def patient_careplans(request, patient_id):
    token = request.session.get('auth_token')

    try:
        resp = requests.get(
            f'{settings.BACKEND_URL}/api/patients_careplans/{patient_id}/',
            headers={'Authorization': f'Token {token}'},
            timeout=5,
        )
        if resp.status_code != 200:
            request.session.flush()
            return redirect('login')
    except requests.exceptions.RequestException:
        return render(request, 'login.html', {'error': 'Unable to reach the server.'})

    return render(request, 'add_record/careplans.html', {'patient_id': patient_id,
                                                        'patient_first': resp.json().get('first', ''),
                                                        'patient_last': resp.json().get('last', ''),
                                                        'careplans': resp.json().get('careplans', [])})

@token_login_required
def patient_conditions(request, patient_id):
    token = request.session.get('auth_token')
    try:
        resp = requests.get(
            f'{settings.BACKEND_URL}/api/patients_conditions/{patient_id}/',
            headers={'Authorization': f'Token {token}'},
            timeout=5,
        )
        if resp.status_code != 200:
            request.session.flush()
            return redirect('login')
    except requests.exceptions.RequestException:
        return render(request, 'login.html', {'error': 'Unable to reach the server.'})

    return render(request, 'add_record/conditions.html', {'patient_id': patient_id,
                                                        'patient_first': resp.json().get('first', ''),
                                                        'patient_last': resp.json().get('last', ''),
                                                        'conditions': resp.json().get('conditions', [])})

@token_login_required
def patient_devices(request, patient_id):   
    token = request.session.get('auth_token')
    try:
        resp = requests.get(
            f'{settings.BACKEND_URL}/api/patients_devices/{patient_id}/',
            headers={'Authorization': f'Token {token}'},
            timeout=5,
        )
        if resp.status_code != 200:
            request.session.flush()
            return redirect('login')
    except requests.exceptions.RequestException:
        return render(request, 'login.html', {'error': 'Unable to reach the server.'})

    return render(request, 'add_record/devices.html', {'patient_id': patient_id,
                                                        'patient_first': resp.json().get('first', ''),
                                                        'patient_last': resp.json().get('last', ''),
                                                        'devices': resp.json().get('devices', [])})

@token_login_required
def patient_imaging_studies(request, patient_id):
    token = request.session.get('auth_token')
    try:
        resp = requests.get(
            f'{settings.BACKEND_URL}/api/patients_imaging_studies/{patient_id}/',
            headers={'Authorization': f'Token {token}'},
            timeout=5,
        )
        if resp.status_code != 200:
            request.session.flush()
            return redirect('login')
    except requests.exceptions.RequestException:
        return render(request, 'login.html', {'error': 'Unable to reach the server.'})
    
    return render(request, 'add_record/imaging_studies.html', {'patient_id': patient_id,
                                                        'patient_first': resp.json().get('first', ''),
                                                        'patient_last': resp.json().get('last', ''),
                                                        'imaging_studies': resp.json().get('imaging_studies', [])})

@token_login_required
def patient_immunizations(request, patient_id):
    token = request.session.get('auth_token')
    try:
        resp = requests.get(
            f'{settings.BACKEND_URL}/api/patients_immunizations/{patient_id}/',
            headers={'Authorization': f'Token {token}'},
            timeout=5,
        )
        if resp.status_code != 200:
            request.session.flush()
            return redirect('login')
    except requests.exceptions.RequestException:
        return render(request, 'login.html', {'error': 'Unable to reach the server.'})
       
    return render(request, 'add_record/immunizations.html', {'patient_id': patient_id,
                                                           'patient_first': resp.json().get('first', ''),
                                                           'patient_last': resp.json().get('last', ''),
                                                           'immunizations': resp.json().get('immunizations', [])})

@token_login_required
def patient_medications(request, patient_id):
    token = request.session.get('auth_token')
    try:
        resp = requests.get(
            f'{settings.BACKEND_URL}/api/patients_medications/{patient_id}/',
            headers={'Authorization': f'Token {token}'},
            timeout=5,
        )
        if resp.status_code != 200:
            request.session.flush()
            return redirect('login')
    except requests.exceptions.RequestException:
        return render(request, 'login.html', {'error': 'Unable to reach the server.'})
        
    return render(request, 'add_record/medications.html', {'patient_id': patient_id,
                                                            'patient_first': resp.json().get('first', ''),
                                                            'patient_last': resp.json().get('last', ''),
                                                            'medications': resp.json().get('medications', [])})

@token_login_required
def patient_observations(request, patient_id):
    token = request.session.get('auth_token')
    try:
        resp = requests.get(
            f'{settings.BACKEND_URL}/api/patients_observations/{patient_id}/',
            headers={'Authorization': f'Token {token}'},
            timeout=5,
        )
        if resp.status_code != 200:
            request.session.flush()
            return redirect('login')
    except requests.exceptions.RequestException:
        return render(request, 'login.html', {'error': 'Unable to reach the server.'})
        
    return render(request, 'add_record/observations.html', {'patient_id': patient_id,
                                                            'patient_first': resp.json().get('first', ''),
                                                            'patient_last': resp.json().get('last', ''),
                                                            'observations': resp.json().get('observations', [])})

@token_login_required
def patient_procedures(request, patient_id):
    token = request.session.get('auth_token')
    try:
        resp = requests.get(
            f'{settings.BACKEND_URL}/api/patients_procedures/{patient_id}/',
            headers={'Authorization': f'Token {token}'},
            timeout=5,
        )
        if resp.status_code != 200:
            request.session.flush()
            return redirect('login')
    except requests.exceptions.RequestException:
        return render(request, 'login.html', {'error': 'Unable to reach the server.'})
        
    return render(request, 'add_record/procedures.html', {'patient_id': patient_id,
                                                            'patient_first': resp.json().get('first', ''),
                                                            'patient_last': resp.json().get('last', ''),
                                                            'procedures': resp.json().get('procedures', [])})

##########################################################################################################


@token_login_required
def patient_me(request):
    token = request.session.get('auth_token')
    try:
        resp = requests.get(
            f'{settings.BACKEND_URL}/api/patient/me/',
            headers={'Authorization': f'Token {token}'},
            timeout=5,
        )
    except requests.exceptions.RequestException:
        return render(request, 'login.html', {'error': 'Unable to reach the server.'})

    if resp.status_code != 200:
        request.session.flush()
        return redirect('login')
    
    return render(request, 'individual_patient.html', {'patient': resp.json().get('patient', [])})


@token_login_required
def patient_record_me(request):
    token = request.session.get('auth_token')
    try:
        resp = requests.get(
            f'{settings.BACKEND_URL}/api/patient/me/record/',
            headers={'Authorization': f'Token {token}'},
            timeout=5,
        )
    except requests.exceptions.RequestException:
        return render(request, 'login.html', {'error': 'Unable to reach the server.'})

    if resp.status_code != 200:
        request.session.flush()
        return redirect('login')

    return render(request, 'patient_record_me.html', {'patient_id': resp.json().get('id'),
                                                    'patient_first': resp.json().get('first', ''),
                                                    'patient_last': resp.json().get('last', ''),                                                    
                                                    'allergies': resp.json().get('allergies', []),
                                                    'careplans': resp.json().get('careplans', []),
                                                    'conditions': resp.json().get('conditions', []),
                                                    'devices': resp.json().get('devices', []),
                                                    'imaging_studies': resp.json().get('imaging_studies', []),
                                                    'immunizations': resp.json().get('immunizations', []), 
                                                    'medications': resp.json().get('medications', []), 
                                                    'observations': resp.json().get('observations', []), 
                                                    'procedures': resp.json().get('procedures', [])
                                                    })


###### View records for a specific patient - Doctors & Nurses ###########################################

@token_login_required
def patient_allergies(request, patient_id):
    token = request.session.get('auth_token')

    try:
        resp = requests.get(
            f'{settings.BACKEND_URL}/api/patients_allergies/{patient_id}/',               
            headers={'Authorization': f'Token {token}'},
            timeout=5,
        )
        if resp.status_code != 200:
            request.session.flush()
            return redirect('login')
    except requests.exceptions.RequestException:
        return render(request, 'login.html', {'error': 'Unable to reach the server.'})

    
    return render(request, 'add_record/allergies.html',{'patient_id': patient_id,
                                                        'patient_first': resp.json().get('first', ''),
                                                        'patient_last': resp.json().get('last', ''),
                                                        'allergies': resp.json().get('allergies', []),})

@token_login_required
def patient_careplans(request, patient_id):
    token = request.session.get('auth_token')

    try:
        resp = requests.get(
            f'{settings.BACKEND_URL}/api/patients_careplans/{patient_id}/',
            headers={'Authorization': f'Token {token}'},
            timeout=5,
        )
        if resp.status_code != 200:
            request.session.flush()
            return redirect('login')
    except requests.exceptions.RequestException:
        return render(request, 'login.html', {'error': 'Unable to reach the server.'})

    return render(request, 'add_record/careplans.html', {'patient_id': patient_id,
                                                        'patient_first': resp.json().get('first', ''),
                                                        'patient_last': resp.json().get('last', ''),
                                                        'careplans': resp.json().get('careplans', [])})

@token_login_required
def patient_conditions(request, patient_id):
    token = request.session.get('auth_token')
    try:
        resp = requests.get(
            f'{settings.BACKEND_URL}/api/patients_conditions/{patient_id}/',
            headers={'Authorization': f'Token {token}'},
            timeout=5,
        )
        if resp.status_code != 200:
            request.session.flush()
            return redirect('login')
    except requests.exceptions.RequestException:
        return render(request, 'login.html', {'error': 'Unable to reach the server.'})

    return render(request, 'add_record/conditions.html', {'patient_id': patient_id,
                                                        'patient_first': resp.json().get('first', ''),
                                                        'patient_last': resp.json().get('last', ''),
                                                        'conditions': resp.json().get('conditions', [])})

@token_login_required
def patient_devices(request, patient_id):   
    token = request.session.get('auth_token')
    try:
        resp = requests.get(
            f'{settings.BACKEND_URL}/api/patients_devices/{patient_id}/',
            headers={'Authorization': f'Token {token}'},
            timeout=5,
        )
        if resp.status_code != 200:
            request.session.flush()
            return redirect('login')
    except requests.exceptions.RequestException:
        return render(request, 'login.html', {'error': 'Unable to reach the server.'})

    return render(request, 'add_record/devices.html', {'patient_id': patient_id,
                                                        'patient_first': resp.json().get('first', ''),
                                                        'patient_last': resp.json().get('last', ''),
                                                        'devices': resp.json().get('devices', [])})

@token_login_required
def patient_imaging_studies(request, patient_id):
    token = request.session.get('auth_token')
    try:
        resp = requests.get(
            f'{settings.BACKEND_URL}/api/patients_imaging_studies/{patient_id}/',
            headers={'Authorization': f'Token {token}'},
            timeout=5,
        )
        if resp.status_code != 200:
            request.session.flush()
            return redirect('login')
    except requests.exceptions.RequestException:
        return render(request, 'login.html', {'error': 'Unable to reach the server.'})
    
    return render(request, 'add_record/imaging_studies.html', {'patient_id': patient_id,
                                                        'patient_first': resp.json().get('first', ''),
                                                        'patient_last': resp.json().get('last', ''),
                                                        'imaging_studies': resp.json().get('imaging_studies', [])})

@token_login_required
def patient_immunizations(request, patient_id):
    token = request.session.get('auth_token')
    try:
        resp = requests.get(
            f'{settings.BACKEND_URL}/api/patients_immunizations/{patient_id}/',
            headers={'Authorization': f'Token {token}'},
            timeout=5,
        )
        if resp.status_code != 200:
            request.session.flush()
            return redirect('login')
    except requests.exceptions.RequestException:
        return render(request, 'login.html', {'error': 'Unable to reach the server.'})
       
    return render(request, 'add_record/immunizations.html', {'patient_id': patient_id,
                                                           'patient_first': resp.json().get('first', ''),
                                                           'patient_last': resp.json().get('last', ''),
                                                           'immunizations': resp.json().get('immunizations', [])})

@token_login_required
def patient_medications(request, patient_id):
    token = request.session.get('auth_token')
    try:
        resp = requests.get(
            f'{settings.BACKEND_URL}/api/patients_medications/{patient_id}/',
            headers={'Authorization': f'Token {token}'},
            timeout=5,
        )
        if resp.status_code != 200:
            request.session.flush()
            return redirect('login')
    except requests.exceptions.RequestException:
        return render(request, 'login.html', {'error': 'Unable to reach the server.'})
        
    return render(request, 'add_record/medications.html', {'patient_id': patient_id,
                                                            'patient_first': resp.json().get('first', ''),
                                                            'patient_last': resp.json().get('last', ''),
                                                            'medications': resp.json().get('medications', [])})

@token_login_required
def patient_observations(request, patient_id):
    token = request.session.get('auth_token')
    try:
        resp = requests.get(
            f'{settings.BACKEND_URL}/api/patients_observations/{patient_id}/',
            headers={'Authorization': f'Token {token}'},
            timeout=5,
        )
        if resp.status_code != 200:
            request.session.flush()
            return redirect('login')
    except requests.exceptions.RequestException:
        return render(request, 'login.html', {'error': 'Unable to reach the server.'})
        
    return render(request, 'add_record/observations.html', {'patient_id': patient_id,
                                                            'patient_first': resp.json().get('first', ''),
                                                            'patient_last': resp.json().get('last', ''),
                                                            'observations': resp.json().get('observations', [])})

@token_login_required
def patient_procedures(request, patient_id):
    token = request.session.get('auth_token')
    try:
        resp = requests.get(
            f'{settings.BACKEND_URL}/api/patients_procedures/{patient_id}/',
            headers={'Authorization': f'Token {token}'},
            timeout=5,
        )
        if resp.status_code != 200:
            request.session.flush()
            return redirect('login')
    except requests.exceptions.RequestException:
        return render(request, 'login.html', {'error': 'Unable to reach the server.'})
        
    return render(request, 'add_record/procedures.html', {'patient_id': patient_id,
                                                            'patient_first': resp.json().get('first', ''),
                                                            'patient_last': resp.json().get('last', ''),
                                                            'procedures': resp.json().get('procedures', [])})

##########################################################################################################
