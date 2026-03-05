from django.urls import path
from . import views

urlpatterns = [
    path("candidates/", views.candidate_list, name="candidate_list"),
    path("create/", views.candidate_create, name="candidate_create"),
    path("<int:candidate_id>/delete/", views.candidate_delete, name="candidate_delete"), 
    path("votes/create/", views.vote_create, name="vote_create"),
    path("votes/me/", views.my_vote_status, name="my_vote_status"),

    path("admin/dashboard/", views.dashboard_stats, name="dashboard_stats"),
    path("vote-count/", views.candidate_vote_counts, name="vote_count"),

]