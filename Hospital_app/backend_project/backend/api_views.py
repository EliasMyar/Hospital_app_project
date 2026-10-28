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

    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return JsonResponse({'error': 'Email and password are required'}, status=400)

    result = perform_login(request, username, password)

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

    patients = list(Patients.objects.all().values('id', 'prefix', 'first', 'middle',
                    'last', 'suffix', 'birthdate', 'gender',
                    'marital', 'deathdate', 'maiden', 'race',
                    'ethnicity'))
    return JsonResponse({'patients': patients})


@token_required
@role_required(UserProfile.NURSE, UserProfile.DOCTOR)
def api_patient_search(request):
    q = request.GET.get('q', '').strip()
    if len(q) < 2:
        return JsonResponse({'results': []})

    role = request.auth_user.userprofile.hospital_role

    if role == UserProfile.NURSE:

        patients = Patients.objects.filter(Q(first__icontains=q) | Q(last__icontains=q)
                                            ).order_by('last', 'first').values('id', 'first', 'last', 'birthdate')[:10]
        
        results = [
            {'id': p['id'], 'name': f"{p['first']} {p['last']}", 'birthdate': p['birthdate']}
            for p in patients
        ]
        return JsonResponse({'results': results})
    elif role == UserProfile.DOCTOR:

        patients = Patients.objects.filter(Q(first__icontains=q) | Q(last__icontains=q)
                                           ).order_by('last', 'first').values('id', 'prefix', 'first',
                                                                              'middle', 'last', 'suffix', 
                                                                              'birthdate', 'gender', 'marital',
                                                                              'deathdate', 'maiden', 'race', 'ethnicity'
                                                                              )[:10]

        results = [{'id' : p['id'], 'prefix': p['prefix'], 'first': p['first'], 'middle': p['middle'],
                    'last': p['last'], 'suffix': p['suffix'], 'birthdate':p['birthdate'], 'gender': p['gender'],
                    'marital': p['marital'], 'deathdate': p['deathdate'], 'maiden': p['maiden'], 'race': p['race'],
                    'ethnicity': p['ethnicity']} for p in patients]
        return JsonResponse({'results': results})

@token_required
@role_required(UserProfile.NURSE, UserProfile.DOCTOR)
def api_patient_record(request, patient_id):    

    patient = get_object_or_404(Patients, id=patient_id)
    allergies = Allergies.objects.filter(patient=patient).count()
    careplans = Careplans.objects.filter(patient=patient).count()
    conditions = Conditions.objects.filter(patient=patient).count()
    devices = Devices.objects.filter(patient=patient).count()
    imaging_studies = ImagingStudies.objects.filter(patient=patient).count()
    immunizations = Immunizations.objects.filter(patient=patient).count()
    medications = Medications.objects.filter(patient=patient).count()
    observations = Observations.objects.filter(patient=patient).count()
    procedures = Procedures.objects.filter(patient=patient).count()


    if request.auth_user.userprofile.hospital_role == UserProfile.NURSE:
        return JsonResponse({ 
            'id': patient.id,
            'first': patient.first,
            'last': patient.last,
            'allergies': allergies,       
            'devices': devices,        
            'immunizations': immunizations,
            'medications': medications,
            })
    
    elif request.auth_user.userprofile.hospital_role == UserProfile.DOCTOR:
        return JsonResponse({
            'id': patient.id,
            'first': patient.first,
            'last': patient.last,
            'allergies': allergies,
            'careplans': careplans,
            'conditions': conditions,
            'devices': devices,
            'imaging_studies': imaging_studies,
            'immunizations': immunizations,
            'medications': medications,
            'observations': observations,
            'procedures': procedures,
        })


###### View Individual patient records ##################################

@token_required
@role_required(UserProfile.NURSE, UserProfile.DOCTOR, UserProfile.PATIENT)
def api_patient_allergies(request, patient_id):

    roles = [UserProfile.DOCTOR, UserProfile.NURSE]
    if request.auth_user.userprofile.hospital_role in roles:
        patient = get_object_or_404(Patients, id=patient_id)
        allergies = Allergies.objects.filter(patient=patient) 

        return JsonResponse({
            'id': patient.id,
            'first': patient.first,
            'last': patient.last,
            'allergies': list(allergies.values('start', 'stop', 'type', 'category', 'description', 'reaction1', 'reaction2', 'description1', 'description2', 'severity1', 'severity2')),
        })
    elif request.auth_user.userprofile.hospital_role == UserProfile.PATIENT:
        p_id = request.auth_user.userprofile.patient_id
        patient = get_object_or_404(Patients, id=p_id)
        allergies = Allergies.objects.filter(patient=patient) 

        return JsonResponse({
            'id': patient.id,
            'first': patient.first,
            'last': patient.last,
            'allergies': list(allergies.values('start', 'stop', 'type', 'category', 'description', 'reaction1', 'reaction2', 'description1', 'description2', 'severity1', 'severity2')),
        })


@token_required
@role_required(UserProfile.DOCTOR, UserProfile.PATIENT)
def api_patient_careplans(request, patient_id):

    if request.auth_user.userprofile.hospital_role == UserProfile.DOCTOR:
        patient = get_object_or_404(Patients, id=patient_id)
        careplans = Careplans.objects.filter(patient=patient)
        return JsonResponse({
            'id': patient.id,
            'first': patient.first,
            'last': patient.last,
            'careplans': list(careplans.values('start', 'stop', 'reasondescription', 'description')),
        })
    elif request.auth_user.userprofile.hospital_role == UserProfile.PATIENT:
        p_id = request.auth_user.userprofile.patient_id
        patient = get_object_or_404(Patients, id=p_id)
        careplans = Careplans.objects.filter(patient=patient)
        return JsonResponse({
            'id': patient.id,
            'first': patient.first,
            'last': patient.last,
            'careplans': list(careplans.values('start', 'stop', 'reasondescription', 'description')),
        })

@token_required
@role_required(UserProfile.DOCTOR, UserProfile.PATIENT)
def api_patient_conditions(request, patient_id):

    if request.auth_user.userprofile.hospital_role == UserProfile.DOCTOR:
        patient = get_object_or_404(Patients, id=patient_id)
        conditions = Conditions.objects.filter(patient=patient)

        return JsonResponse({
            'id': patient.id,
            'first': patient.first,
            'last': patient.last,
            'conditions': list(conditions.values('start', 'stop', 'description')),
        })
    elif request.auth_user.userprofile.hospital_role == UserProfile.PATIENT:
        p_id = request.auth_user.userprofile.patient_id
        patient = get_object_or_404(Patients, id=p_id)
        conditions = Conditions.objects.filter(patient=patient)

        return JsonResponse({
            'id': patient.id,
            'first': patient.first,
            'last': patient.last,
            'conditions': list(conditions.values('start', 'stop', 'description')),
        })

@token_required
@role_required(UserProfile.NURSE, UserProfile.DOCTOR, UserProfile.PATIENT)
def api_patient_devices(request, patient_id):

    roles = [UserProfile.DOCTOR, UserProfile.NURSE]
    if request.auth_user.userprofile.hospital_role in roles:
        patient = get_object_or_404(Patients, id=patient_id)
        devices = Devices.objects.filter(patient=patient)

        return JsonResponse({
            'id': patient.id,
            'first': patient.first,
            'last': patient.last,
            'devices': list(devices.values('start', 'stop', 'description')),
        })
    elif request.auth_user.userprofile.hospital_role == UserProfile.PATIENT:
        p_id = request.auth_user.userprofile.patient_id
        patient = get_object_or_404(Patients, id=p_id)
        devices = Devices.objects.filter(patient=patient)

        return JsonResponse({
            'id': patient.id,
            'first': patient.first,
            'last': patient.last,
            'devices': list(devices.values('start', 'stop', 'description')),
        })

@token_required
@role_required(UserProfile.DOCTOR, UserProfile.PATIENT)
def api_patient_imaging_studies(request, patient_id):

    if request.auth_user.userprofile.hospital_role == UserProfile.DOCTOR:
        patient = get_object_or_404(Patients, id=patient_id)
        imaging_studies = ImagingStudies.objects.filter(patient=patient)

        return JsonResponse({
            'id': patient.id,
            'first': patient.first,
            'last': patient.last,
            'imaging_studies': list(imaging_studies.values('date', 'modality_description', 'bodysite_description', 'sop_description')),
        })
    elif request.auth_user.userprofile.hospital_role == UserProfile.PATIENT:
        p_id = request.auth_user.userprofile.patient_id
        patient = get_object_or_404(Patients, id=p_id)
        imaging_studies = ImagingStudies.objects.filter(patient=patient)

        return JsonResponse({
            'id': patient.id,
            'first': patient.first,
            'last': patient.last,
            'imaging_studies': list(imaging_studies.values('date', 'modality_description', 'bodysite_description', 'sop_description')),
        })

@token_required
@role_required(UserProfile.NURSE, UserProfile.DOCTOR, UserProfile.PATIENT)
def api_patient_immunizations(request, patient_id):

    roles = [UserProfile.DOCTOR, UserProfile.NURSE]
    if request.auth_user.userprofile.hospital_role in roles:
        patient = get_object_or_404(Patients, id=patient_id)
        immunizations = Immunizations.objects.filter(patient=patient)
        return JsonResponse({
            'id': patient.id,
            'first': patient.first,
            'last': patient.last,
            'immunizations': list(immunizations.values('date', 'description')),
        })
    elif request.auth_user.userprofile.hospital_role == UserProfile.PATIENT:
        p_id = request.auth_user.userprofile.patient_id
        patient = get_object_or_404(Patients, id=p_id)
        immunizations = Immunizations.objects.filter(patient=patient)
        return JsonResponse({
            'id': patient.id,
            'first': patient.first,
            'last': patient.last,
            'immunizations': list(immunizations.values('date', 'description')),
        })

@token_required
@role_required(UserProfile.NURSE, UserProfile.DOCTOR, UserProfile.PATIENT)
def api_patient_medications(request, patient_id):

    roles = [UserProfile.DOCTOR, UserProfile.NURSE]
    if request.auth_user.userprofile.hospital_role in roles:
        patient = get_object_or_404(Patients, id=patient_id)
        medications = Medications.objects.filter(patient=patient)
        return JsonResponse({
            'id': patient.id,
            'first': patient.first,
            'last': patient.last,
            'medications': list(medications.values('start', 'stop', 'reasondescription', 'description')),
        })
    elif request.auth_user.userprofile.hospital_role == UserProfile.PATIENT:
        p_id = request.auth_user.userprofile.patient_id
        patient = get_object_or_404(Patients, id=p_id)
        medications = Medications.objects.filter(patient=patient)
        return JsonResponse({
            'id': patient.id,
            'first': patient.first,
            'last': patient.last,
            'medications': list(medications.values('start', 'stop', 'reasondescription', 'description')),
        })

@token_required
@role_required(UserProfile.DOCTOR, UserProfile.PATIENT)
def api_patient_observations(request, patient_id):

    if request.auth_user.userprofile.hospital_role == UserProfile.DOCTOR:
        patient = get_object_or_404(Patients, id=patient_id)
        observations = Observations.objects.filter(patient=patient)
        return JsonResponse({
            'id': patient.id,
            'first': patient.first,
            'last': patient.last,
            'observations': list(observations.values('date', 'category', 'value', 'units', 'description')),
        })
    elif  request.auth_user.userprofile.hospital_role == UserProfile.PATIENT:        
        p_id = request.auth_user.userprofile.patient_id
        if p_id is None:
                return JsonResponse({'error': 'No patient record linked to this account'}, status=404)
        patient = get_object_or_404(Patients, id=p_id)
        observations = Observations.objects.filter(patient=patient)
        return JsonResponse({
            'id': patient.id,
            'first': patient.first,
            'last': patient.last,
            'observations': list(observations.values('date', 'category', 'value', 'units', 'description')),
        })
    
@token_required
@role_required(UserProfile.DOCTOR, UserProfile.PATIENT)
def api_patient_procedures(request, patient_id):

    if request.auth_user.userprofile.hospital_role == UserProfile.DOCTOR:
        patient = get_object_or_404(Patients, id=patient_id)
        procedures = Procedures.objects.filter(patient=patient)

        return JsonResponse({
            'id': patient.id,
            'first': patient.first,
            'last': patient.last,
            'procedures': list(procedures.values('start', 'stop', 'reasondescription', 'description')),
        })
    elif request.auth_user.userprofile.hospital_role == UserProfile.PATIENT:
        p_id = request.auth_user.userprofile.patient_id
        if p_id is None:
                return JsonResponse({'error': 'No patient record linked to this account'}, status=404)
        patient = get_object_or_404(Patients, id=p_id)
        procedures = Procedures.objects.filter(patient=patient)

        return JsonResponse({
            'id': patient.id,
            'first': patient.first,
            'last': patient.last,
            'procedures': list(procedures.values('start', 'stop', 'reasondescription', 'description')),
        })

#######################################################################################################
@token_required
@role_required(UserProfile.PATIENT)
def api_patient_me(request):
    patient_id = request.auth_user.userprofile.patient_id
    if patient_id is None:
        return JsonResponse({'error': 'No patient record linked to this account'}, status=404)

    patient = Patients.objects.filter(id=patient_id).values().first()

    return JsonResponse({'patient' : patient})


@token_required
@role_required(UserProfile.PATIENT)
def api_patient_record_me(request):
    patient_id = request.auth_user.userprofile.patient_id
    if patient_id is None:
        return JsonResponse({'error': 'No patient record linked to this account'}, status=404)

    patient = get_object_or_404(Patients, id=patient_id)
    allergies = Allergies.objects.filter(patient=patient).count()
    careplans = Careplans.objects.filter(patient=patient).count()
    conditions = Conditions.objects.filter(patient=patient).count()
    devices = Devices.objects.filter(patient=patient).count()
    imaging_studies = ImagingStudies.objects.filter(patient=patient).count()
    immunizations = Immunizations.objects.filter(patient=patient).count()
    medications = Medications.objects.filter(patient=patient).count()
    observations = Observations.objects.filter(patient=patient).count()
    procedures = Procedures.objects.filter(patient=patient).count()

    return JsonResponse({
                'id': patient.id,
                'first': patient.first,
                'last': patient.last,
                'allergies': allergies,
                'careplans': careplans,
                'conditions': conditions,
                'devices': devices,
                'imaging_studies': imaging_studies,
                'immunizations': immunizations,
                'medications': medications,
                'observations': observations,
                'procedures': procedures,
            })