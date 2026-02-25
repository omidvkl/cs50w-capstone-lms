from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("login", views.login_view, name="login"),
    path("logout", views.logout_view, name="logout"),
    path("register", views.register, name="register"),
    path("course/<int:course_id>", views.course_details, name="course_details"),
    path("course/<int:course_id>/enroll", views.enroll, name="enroll"),
    path("course/<int:course_id>/lesson/<int:lesson_id>", views.lesson_view, name="lesson_view"),
    path("my_courses", views.my_courses, name="my_courses"),
    path("quiz/<int:quiz_id>", views.quiz_view, name="quiz_view"),
    path("create", views.create_course, name="create_course"),
    path("course/<int:course_id>/edit", views.edit_course, name="edit_course"),
    path("course/<int:course_id>/delete", views.delete_course, name="delete_course"),
    path("profile", views.profile_view, name="profile"),
    path("course/<int:course_id>/comment", views.add_comment, name="add_comment"),
]