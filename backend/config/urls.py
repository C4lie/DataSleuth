from django.urls import path
from rest_framework.decorators import api_view
from rest_framework.response import Response
from datasets import views


@api_view(['GET'])
def health(request):
    return Response({'status': 'ok', 'service': 'DataSleuth'})


urlpatterns = [
    path('api/health/', health),
    path('api/datasets/', views.dataset_list),
    path('api/datasets/upload/', views.upload),
    path('api/datasets/<uuid:dataset_id>/profile/', views.profile),
    path('api/datasets/<uuid:dataset_id>/issues/', views.issues),
    path('api/datasets/<uuid:dataset_id>/recommendations/', views.recommendations),
    path('api/datasets/<uuid:dataset_id>/preview-clean/', views.preview_clean),
    path('api/datasets/<uuid:dataset_id>/clean/', views.apply_clean),
    path('api/datasets/<uuid:dataset_id>/download/', views.download),
    path('api/datasets/<uuid:dataset_id>/history/', views.history),
    path('api/datasets/<uuid:dataset_id>/report/', views.report),
]
