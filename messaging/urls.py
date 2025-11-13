from django.urls import path
from . import views

app_name = 'messaging'

urlpatterns = [
    path('', views.message_list, name='message_list'),
    path('compose/', views.compose_message, name='compose_message'),
    path('<int:message_id>/', views.message_detail, name='message_detail'),
    path('sent/', views.sent_messages, name='sent_messages'),
]