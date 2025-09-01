
# whatsapp_clone/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # Authentication
    path('', views.login_view, name='home'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    
    # Chats
    path('chats/', views.chats_view, name='chats'),
    path('chat/<uuid:chat_id>/', views.chat_detail_view, name='chat_detail'),
    path('start-chat/<int:user_id>/', views.start_private_chat, name='start_chat'),
    path('send-message/', views.send_message, name='send_message'),
    path('create-group/', views.create_group, name='create_group'),
    path('leave-group/<uuid:chat_id>/', views.leave_group, name='leave_group'),
    
    # Status
    path('status/', views.status_list_view, name='status_list'),
    path('status/create/', views.create_status, name='create_status'),
    path('status/<uuid:status_id>/', views.view_status, name='view_status'),
    path('status/<uuid:status_id>/delete/', views.delete_status, name='delete_status'),
    
    # Communities
    path('communities/', views.communities_view, name='communities'),
    path('communities/create/', views.create_community, name='create_community'),
    path('communities/<uuid:community_id>/', views.community_detail, name='community_detail'),
    
    # Calls
    path('calls/', views.calls_view, name='calls'),
    path('call/<int:user_id>/', views.make_call, name='make_call'),
    path('call/<int:user_id>/<str:call_type>/', views.make_call, name='make_call_type'),
    
    # User actions
    path('block/<int:user_id>/', views.block_user, name='block_user'),
    path('unblock/<int:user_id>/', views.unblock_user, name='unblock_user'),
    path('search/', views.user_search, name='user_search'),
    
    # AJAX endpoints
    path('typing/', views.update_typing_status, name='update_typing_status'),
]