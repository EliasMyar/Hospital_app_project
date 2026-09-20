import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from .auth import token_required

from .services import perform_login, perform_sign_up
from .models import AuthToken, UserProfile, Patients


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
    
