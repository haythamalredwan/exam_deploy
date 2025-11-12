from django.urls import path
from . import views

urlpatterns = [
    path('', views.regitser, name='auth'),
    path('login/',views.login_view, name='login'),
    path('logout', views.logout, name='logout'),
    path('dashboard', views.dashboard, name='dashboard'),
    path('game/create/',views.create_game, name='create_game'),
    path('game/<int:pk>/edit/', views.edit_game, name='edit_game'),
    path('game/<int:pk>/delete/', views.delete_game, name='delete_game'),
    path('game/<int:pk>/', views.game_detail, name='game_detail'),
]