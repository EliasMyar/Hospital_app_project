import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from .auth import token_required, role_required
from django.shortcuts import get_object_or_404
from django.db.models import Q

from .services import perform_login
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
@token_required
@require_POST
def api_logout(request):
    request.auth_user.authtoken.delete()
    return JsonResponse({'success': True})

@token_required
@role_required(UserProfile.DOCTOR)
def api_patients(request):
    patients = list(Patients.objects.all().values())
    return JsonResponse(patients, safe=False)

@token_required
@role_required(UserProfile.DOCTOR)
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

@token_required
@role_required(UserProfile.NURSE)
def api_patient_search(request):
    q = request.GET.get('q', '').strip()
    if len(q) < 2:
        return JsonResponse({'results': []})

    patients = Patients.objects.filter(
        Q(first__icontains=q) | Q(last__icontains=q)
    ).values('id', 'first', 'last', 'birthdate')[:10]

    results = [
        {'id': p['id'], 'name': f"{p['first']} {p['last']}", 'birthdate': p['birthdate']}
        for p in patients
    ]
    return JsonResponse({'results': results})

@token_required
@role_required(UserProfile.NURSE)
def api_patient_header(request, patient_id):
    patient = get_object_or_404(Patients, id=patient_id)
    return JsonResponse({
        'patient_id': patient.id,
        'first': patient.first,
        'last': patient.last,
    })

@token_required
@role_required(UserProfile.NURSE)
def api_patient_list(request,patient_id):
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
            'allergies': list(allergies.values('start', 'stop')),
            'careplans': list(careplans.values('start', 'stop')),
            'conditions': list(conditions.values('start', 'stop')),
            'devices': list(devices.values('start', 'stop')),
            'imaging_studies': list(imaging_studies.values('date')),
            'immunizations': list(immunizations.values('date')),
            'medications': list(medications.values('start', 'stop')),
            'observations': list(observations.values('date')),
            'procedures': list(procedures.values('start', 'stop')),
            # only sending the fields that are needed for the frontend to display, not all fields from the database  
    })