from django.urls import path, include
from . import views

urlpatterns = [
    path('', views.inscricao, name='home'),
    path('inscricao/', views.inscricao, name='inscricao'),
    path('valida_inscricao/', views.valida_inscricao, name='valida_inscricao'),
    path('obrigado/', views.obrigado, name='obrigado'),
    path('envia_email/', views.envia_email, name='envia_email')
]
