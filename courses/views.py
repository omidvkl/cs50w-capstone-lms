from django.shortcuts import render
from .models import Course
from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.shortcuts import render, HttpResponseRedirect
from django.urls import reverse
from .models import User
from django.shortcuts import get_object_or_404, render
from django.http import HttpResponseRedirect
from .models import Course, Lesson, Enrollment, User, Quiz, Question, Comment
from .forms import CourseForm
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

def index(request):
    query = request.GET.get('q')
    if query:
        courses = Course.objects.filter(title__icontains=query)
    else:
        courses = Course.objects.all()
    return render(request, "courses/index.html", {"courses": courses})

def login_view(request):
    if request.method == "POST":
        # دریافت اطلاعات از فرم
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "courses/login.html", {"message": "Invalid username and/or password."})
    return render(request, "courses/login.html")

def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))

def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]
        # دریافت پسوردها و چک کردن مطابقت
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]

        if password != confirmation:
            return render(request, "courses/register.html", {"message": "Passwords must match."})

        # تلاش برای ساخت کاربر جدید
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "courses/register.html", {"message": "Username already taken."})
        
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    return render(request, "courses/register.html")

def course_details(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    lessons = course.lessons.all().order_by('order')
    
    is_enrolled = False
    if request.user.is_authenticated:
        is_enrolled = Enrollment.objects.filter(user=request.user, course=course).exists()
    
    return render(request, "courses/course_details.html", {
        "course": course,
        "lessons": lessons,
        "is_enrolled": is_enrolled
    })

def enroll(request, course_id):
    if request.method == "POST" and request.user.is_authenticated:
        course = get_object_or_404(Course, pk=course_id)
        Enrollment.objects.get_or_create(user=request.user, course=course)
        return HttpResponseRedirect(reverse("course_details", args=[course_id]))
    return HttpResponseRedirect(reverse("login"))

def lesson_view(request, course_id, lesson_id):
    course = get_object_or_404(Course, pk=course_id)
    # امنیت: فقط اگر دانشجو ثبت‌نام کرده باشد بتواند درس را ببیند
    if not Enrollment.objects.filter(user=request.user, course=course).exists():
        return HttpResponseRedirect(reverse("course_details", args=[course_id]))
    
    lesson = get_object_or_404(Lesson, pk=lesson_id, course=course)
    return render(request, "courses/lesson.html", {
        "course": course,
        "lesson": lesson
    })

def my_courses(request):
    if not request.user.is_authenticated:
        return HttpResponseRedirect(reverse("login"))
    
    # پیدا کردن تمام دوره‌هایی که کاربر در آن‌ها ثبت‌نام کرده
    enrollments = Enrollment.objects.filter(user=request.user)
    return render(request, "courses/my_courses.html", {
        "enrollments": enrollments
    })

def quiz_view(request, quiz_id):
    quiz = get_object_or_404(Quiz, pk=quiz_id)
    questions = quiz.questions.all()
    return render(request, "courses/quiz.html", {
        "quiz": quiz,
        "questions": questions
    })

def quiz_view(request, quiz_id):
    # حالا که Quiz ایمپورت شده، این خط دیگر ارور نمی‌دهد
    quiz = get_object_or_404(Quiz, pk=quiz_id)
    questions = quiz.questions.all()
    return render(request, "courses/quiz.html", {
        "quiz": quiz,
        "questions": questions
    })

def create_course(request):
    if request.method == "POST":
        form = CourseForm(request.POST) 
        if form.is_valid():
            new_course = form.save(commit=False) 
            
            new_course.instructor = request.user 
            
            new_course.save()
            
            return HttpResponseRedirect(reverse("index"))
    else:
        form = CourseForm()
    
    return render(request, "courses/create_course.html", {"form": form})

# برای ویرایش دوره
def edit_course(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    # امنیت: فقط مدرس همان دوره اجازه ویرایش دارد
    if not request.user.is_authenticated or course.instructor != request.user:
        return HttpResponseRedirect(reverse("index"))

    if request.method == "POST":
        form = CourseForm(request.POST, instance=course)
        if form.is_valid():
            form.save()
            return HttpResponseRedirect(reverse("course_details", args=[course.id]))
    else:
        form = CourseForm(instance=course)
    
    return render(request, "courses/edit_course.html", {
        "form": form,
        "course": course
    })

# برای حذف دوره
def delete_course(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    # امنیت: فقط مدرس همان دوره اجازه حذف دارد
    if request.user.is_authenticated and course.instructor == request.user:
        course.delete()
    return HttpResponseRedirect(reverse("index"))

def add_comment(request, course_id):
    if request.method == "POST" and request.user.is_authenticated:
        course = get_object_or_404(Course, pk=course_id)
        text = request.POST.get("comment_text")
        if text:
            Comment.objects.create(course=course, user=request.user, text=text)
    return HttpResponseRedirect(reverse("course_details", args=[course_id]))

def profile_view(request):
    if not request.user.is_authenticated:
        return HttpResponseRedirect(reverse("login"))
    
    # دوره‌هایی که کاربر در آن‌ها ثبت‌نام کرده است
    enrollments = Enrollment.objects.filter(user=request.user)
    
    # دوره‌هایی که اگر کاربر مدرس باشد، خودش ساخته است
    my_created_courses = None
    if hasattr(request.user, 'is_instructor') and request.user.is_instructor:
        my_created_courses = Course.objects.filter(instructor=request.user)
        
    return render(request, "courses/profile.html", {
        "enrollments": enrollments,
        "my_created_courses": my_created_courses
    })