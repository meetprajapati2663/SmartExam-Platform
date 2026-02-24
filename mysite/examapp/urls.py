from django.urls import path
from . import views

urlpatterns = [

    # HOME
    path('', views.home, name='home'),

    # AUTH
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # DASHBOARDS
    path('student-dashboard/', views.student_dashboard, name='student_dashboard'),
    path('faculty-dashboard/', views.faculty_dashboard, name='faculty_dashboard'),

    # COURSE
    path('add-course/', views.add_course, name='add_course'),
    path('add-question/', views.add_question, name='add_question'),

    # EDIT COURSE
    path('edit-course/<int:course_id>/', views.edit_course, name='edit_course'),

    # MANAGE QUESTIONS (Course wise)
    path('manage-questions/<int:course_id>/', views.manage_questions, name='manage_questions'),

    # EDIT SINGLE QUESTION
    path('edit-question/<int:question_id>/', views.edit_question, name='edit_question'),

    # EXAM
    path('exam/<int:id>/', views.give_exam, name='give_exam'),
    path('result/<int:id>/', views.result_page, name='result_page'),

    # LEADERBOARD
    path('leaderboard/<int:id>/', views.leaderboard, name='leaderboard'),

    # CERTIFICATE
    path('certificate/<int:id>/', views.certificate, name='certificate'),
    path('certificate/download/<int:id>/', views.download_certificate, name='download_certificate'),

    # PROFILE
    path('profile/', views.profile_page, name='profile'),
    path('change-password/', views.change_password, name='change_password'),

    path("manage-questions/<int:course_id>/", views.manage_questions, name="manage_questions"),
    path("edit-question/<int:question_id>/", views.edit_question, name="edit_question"),
    path("delete-question/<int:question_id>/", views.delete_question, name="delete_question"),
]