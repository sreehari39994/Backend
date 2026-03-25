from django.urls import path
from . import views
from rest_framework_simplejwt.views import TokenRefreshView

urlpatterns = [
    path('signup/', views.signup, name='signup'),
    path('login/', views.login, name='login'),
    path('logout/', views.logout, name='logout'),
    path("registerFace/", views.register_face,name="register-face"),
    path("verifyFace/", views. verify_face),
    path("face/stats/", views.face_verification_stats, name="face_stats"),
    path("face/toggle/", views.face_verification_toggle, name="face_toggle"),
    path("faces/",views.list_registered_faces,  name="list-faces"),
    path("faces/<int:face_id>/delete/", views.delete_registered_face, name="delete-face"),
    path("verify-admission-number/", views.verify_admission_number, name="verify_admission_number"),


    path("token/refresh/", TokenRefreshView.as_view()),
]