import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from .auth import token_required
from django.shortcuts import get_object_or_404

from .services import perform_login, perform_sign_up
from .models import AuthToken, Procedures, UserProfile, Patients, Allergies, Careplans, Conditions, Devices, ImagingStudies, Immunizations, Medications, Observations


@csrf_exempt
@require_POST
def api_login(request):
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)

    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return JsonResponse({'error': 'Email and password are required'}, status=400)

    result = perform_login(request, email, password)

    if not result.success:
        return JsonResponse({'error': result.error}, status=401)

    AuthToken.objects.filter(user=result.user).delete() # delete existing token - may be expired

    token = AuthToken.objects.create(user=result.user)  # create fresh token for the user

    return JsonResponse({
        'token': token.key,
        'user_id': result.user.id,
        'hospital_role': result.hospital_role,
    })

@csrf_exempt
@require_POST
def api_signup(request):
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)

    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    hospital_role = data.get('hospital_role')

    if not all([username, email, password, hospital_role]):
        return JsonResponse({'error': 'All fields are required'}, status=400)

    if hospital_role not in (UserProfile.DOCTOR, UserProfile.NURSE, UserProfile.PATIENT):
        return JsonResponse({'error': 'Invalid hospital role'}, status=400)
    
    result = perform_sign_up(request, username, email, password, hospital_role)

    if not result.success:
        return JsonResponse({'error': result.error}, status=400)

    token = AuthToken.objects.create(user=result.user)

    return JsonResponse({
        'token': token.key,
        'user_id': result.user.id,
        'hospital_role': result.hospital_role,
    }) 

@csrf_exempt
@token_required
@require_POST
def api_logout(request):
    request.auth_user.authtoken.delete()
    return JsonResponse({'success': True})

@token_required
def api_patients(request):
    patients = list(Patients.objects.all().values())
    return JsonResponse(patients, safe=False)

@token_required
def api_patient_detail(request, patient_id):
    # Fetch the specific patient
    patient = get_object_or_404(Patients, id=patient_id)

    allergies = Allergies.objects.filter(patient=patient) 
    careplans = Careplans.objects.filter(patient=patient)
    conditions = Conditions.objects.filter(patient=patient)
    devices = Devices.objects.filter(patient=patient)
    imaging_studies = ImagingStudies.objects.filter(patient=patient)
    immunizations = Immunizations.objects.filter(patient=patient)
    medications = Medications.objects.filter(patient=patient)
    observations = Observations.objects.filter(patient=patient)
    procedures = Procedures.objects.filter(patient=patient)

    return JsonResponse({
            'patient_first': patient.first,
            'patient_last': patient.last,
            'patient_id': patient.id,
            'allergies': list(allergies.values()),
            'careplans': list(careplans.values()),
            'conditions': list(conditions.values()),
            'devices': list(devices.values()),
            'imaging_studies': list(imaging_studies.values()),
            'immunizations': list(immunizations.values()),
            'medications': list(medications.values()),
            'observations': list(observations.values()),
            'procedures': list(procedures.values()),
 
    })