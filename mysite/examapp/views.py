from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from datetime import datetime
import uuid
import re
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Profile
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Course, Result

from .models import Profile, Course, Question, Result


# ================= HOME =================
def home(request):
    if request.user.is_authenticated:
        if request.user.profile.role == "student":
            return redirect("student_dashboard")
        elif request.user.profile.role == "faculty":
            return redirect("faculty_dashboard")
    return render(request, "examapp/home.html")


# ================= REGISTER =================
def register(request):
    if request.method == "POST":
        full_name = request.POST.get("full_name")
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")
        role = request.POST.get("role")

        if password != confirm_password:
            messages.error(request, "Passwords do not match ❌")
            return redirect("register")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists ❌")
            return redirect("register")

        user = User.objects.create_user(username=username, email=email, password=password)

        name_parts = full_name.split()
        user.first_name = name_parts[0]
        if len(name_parts) > 1:
            user.last_name = " ".join(name_parts[1:])
        user.save()

        user.profile.role = role
        user.profile.save()

        messages.success(request, "Account created successfully 🎉")
        return redirect("login")

    return render(request, "examapp/register.html")


# ================= LOGIN =================
def login_view(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            messages.success(request, "Login Successful ✅")

            if user.profile.role == "student":
                return redirect("student_dashboard")
            else:
                return redirect("faculty_dashboard")
        else:
            messages.error(request, "Invalid Username or Password ❌")

    return render(request, "examapp/login.html")


# ================= LOGOUT =================
@login_required
def logout_view(request):
    logout(request)
    messages.success(request, "Logged Out Successfully 👋")
    return redirect("login")


# ================= STUDENT DASHBOARD =================
@login_required
def student_dashboard(request):
    if request.user.profile.role != "student":
        return redirect("faculty_dashboard")

    courses = Course.objects.all()
    return render(request, "examapp/student_dashboard.html", {"courses": courses})


# ================= FACULTY DASHBOARD =================
@login_required
def faculty_dashboard(request):
    if request.user.profile.role != "faculty":
        return redirect("student_dashboard")

    courses = Course.objects.filter(created_by=request.user)
    return render(request, "examapp/faculty_dashboard.html", {"courses": courses})


# ================= ADD COURSE =================
@login_required
def add_course(request):
    if request.user.profile.role != "faculty":
        return redirect("student_dashboard")

    if request.method == "POST":
        Course.objects.create(
            title=request.POST.get("title"),
            duration=request.POST.get("duration"),
            created_by=request.user
        )
        messages.success(request, "Course Added Successfully 📚")
        return redirect("faculty_dashboard")

    return render(request, "examapp/add_course.html")


# ================= ADD QUESTION =================
@login_required
def add_question(request):
    if request.user.profile.role != "faculty":
        return redirect("student_dashboard")

    courses = Course.objects.filter(created_by=request.user)

    if request.method == "POST":
        Question.objects.create(
            course_id=request.POST.get("course"),
            question=request.POST.get("question"),
            option1=request.POST.get("option1"),
            option2=request.POST.get("option2"),
            option3=request.POST.get("option3"),
            option4=request.POST.get("option4"),
            correct=request.POST.get("correct")
        )

        messages.success(request, "Question Added Successfully ✍️")
        return redirect("faculty_dashboard")

    return render(request, "examapp/add_question.html", {"courses": courses})


# ================= GIVE EXAM =================
@login_required
def give_exam(request, id):
    course = get_object_or_404(Course, id=id)
    questions = Question.objects.filter(course=course)

    full_name = request.user.get_full_name()

    # Agar full name empty ho to username use karo
    if not full_name:
        full_name = request.user.username

    if request.method == "POST":
        score = 0
        for q in questions:
            selected = request.POST.get(str(q.id))
            if selected and int(selected) == q.correct:
                score += 1

        result = Result.objects.create(
            student=request.user,
            course=course,
            score=score,
            total=questions.count()
        )

        return redirect("result_page", result.id)

    return render(request, "examapp/exam.html", {
        "course": course,
        "questions": questions,
        "full_name": full_name   
    })


# ================= RESULT PAGE =================
@login_required
def result_page(request, id):
    result = get_object_or_404(Result, id=id)

    if result.student != request.user:
        return redirect("student_dashboard")

    percentage = (result.score / result.total) * 100 if result.total else 0

    return render(request, "examapp/result.html", {
        "result": result,
        "percentage": percentage
    })


# ================= DOWNLOAD LUXURY CERTIFICATE =================
@login_required
def download_certificate(request, id):
    result = get_object_or_404(Result, id=id)

    if result.student != request.user:
        return redirect("student_dashboard")

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename=Luxury_Certificate_{result.student.username}.pdf'

    p = canvas.Canvas(response, pagesize=A4)
    width, height = A4

    percentage = (result.score / result.total) * 100 if result.total else 0
    issue_date = datetime.now().strftime("%d %B %Y")
    cert_id = str(uuid.uuid4())[:8].upper()

    student_name = " ".join(
        (result.student.get_full_name() or result.student.username).split()
    )

    # ================= GOLD SIDE PANELS =================
    p.setFillColor(colors.HexColor("#C9A227"))
    p.rect(0, 0, 35, height, fill=1)
    p.rect(width - 35, 0, 35, height, fill=1)

    # ================= DOUBLE BORDER =================
    p.setStrokeColor(colors.HexColor("#B8860B"))
    p.setLineWidth(4)
    p.rect(60, 60, width - 120, height - 120)

    p.setLineWidth(1.5)
    p.rect(75, 75, width - 150, height - 150)

    # ================= HEADER =================
    p.setFillColor(colors.HexColor("#102A43"))
    p.setFont("Times-Bold", 34)
    p.drawCentredString(width / 2, height - 140, "CERTIFICATE")

    p.setFont("Times-Roman", 18)
    p.drawCentredString(width / 2, height - 170, "OF ACHIEVEMENT")

    # ================= STUDENT NAME =================
    p.setFillColor(colors.HexColor("#7B1C1C"))
    p.setFont("Times-Bold", 24)
    p.drawCentredString(width / 2, height - 230, student_name)

    # ================= MESSAGE =================
    p.setFillColor(colors.black)
    p.setFont("Times-Italic", 15)

    base_y = height - 270
    message = (
        "For Successfully Completing The Course"
        if percentage >= 50
        else "For Attempting The Course"
    )
    p.drawCentredString(width / 2, base_y, message)

    # ================= RESULT PANEL =================
    panel_y = height - 350

    if percentage >= 50:
        status = "PASS"
        status_color = colors.HexColor("#1B5E20")
        bg_color = colors.HexColor("#E8F5E9")
        quote = "“Achievement comes through dedication and consistency.”"
    else:
        status = "FAIL"
        status_color = colors.red
        bg_color = colors.HexColor("#FDECEA")
        quote = "“Failure is a stepping stone to greater success.”"

    p.setFillColor(bg_color)
    p.roundRect(width / 2 - 200, panel_y, 400, 70, 10, fill=1)

    p.setFillColor(status_color)
    p.setFont("Times-Bold", 22)
    p.drawCentredString(width / 2, panel_y + 25, f"RESULT : {status}")

    # ================= COURSE =================
    p.setFillColor(colors.black)
    p.setFont("Times-Bold", 18)
    p.drawCentredString(width / 2, panel_y - 40, result.course.title)

    # ================= QUOTE =================
    p.setFillColor(colors.HexColor("#555555"))
    p.setFont("Times-Italic", 14)
    p.drawCentredString(width / 2, panel_y - 80, quote)

    # ================= DETAILS =================
    p.setFillColor(colors.black)
    p.setFont("Times-Roman", 13)
    p.drawCentredString(width / 2, panel_y - 120, f"Score: {result.score}/{result.total}")
    p.drawCentredString(width / 2, panel_y - 140, f"Issued On: {issue_date}")
    p.drawCentredString(width / 2, panel_y - 160, f"Certificate ID: {cert_id}")

    # ================= SIGNATURE =================
    p.line(width / 2 - 120, 150, width / 2 + 120, 150)
    p.setFont("Times-Roman", 12)
    p.drawCentredString(width / 2, 130, "Instructor / Director")

    # ================= DEVELOPER BRANDING (INSIDE BORDER PERFECT ALIGNMENT) =================
    footer_line_y = 110
    footer_text1_y = 95
    footer_text2_y = 78

    p.setStrokeColor(colors.HexColor("#C9A227"))
    p.setLineWidth(1.2)
    p.line(width / 2 - 130, footer_line_y, width / 2 + 130, footer_line_y)

    p.setFillColor(colors.HexColor("#8B0000"))
    p.setFont("Times-Italic", 13)
    p.drawCentredString(width / 2, footer_text1_y, "Developed By")

    p.setFillColor(colors.HexColor("#B8860B"))
    p.setFont("Times-Bold", 15)
    p.drawCentredString(width / 2, footer_text2_y, "Meet Prajapati")

    p.save()
    return response
# ================= LEADERBOARD =================
@login_required
def leaderboard(request, id):
    course = get_object_or_404(Course, id=id)

    results = Result.objects.filter(course=course)\
                            .select_related("student")\
                            .order_by("-score", "date_taken")

    return render(request, "examapp/leaderboard.html", {
        "course": course,
        "results": results
    })
# ================= CERTIFICATE PREVIEW =================
@login_required
def certificate(request, id):
    result = get_object_or_404(Result, id=id)

    if result.student != request.user:
        return redirect("student_dashboard")

    percentage = (result.score / result.total) * 100 if result.total else 0

    return render(request, "examapp/certificate.html", {
        "result": result,
        "percentage": percentage
    })
# ================= PROFILE =================
@login_required
def profile_page(request):
    profile, created = Profile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        request.user.first_name = request.POST.get("first_name")
        request.user.last_name = request.POST.get("last_name")

        if request.FILES.get("photo"):
            profile.photo = request.FILES.get("photo")

        request.user.save()
        profile.save()

        messages.success(request, "Profile Updated Successfully 👤")
        return redirect("profile")

    return render(request, "examapp/profile.html", {
        "profile": profile
    })
# ================= CHANGE PASSWORD =================
@login_required
def change_password(request):
    if request.method == "POST":
        current = request.POST.get("current_password")
        new = request.POST.get("new_password")
        confirm = request.POST.get("confirm_password")

        # Current password check
        if not request.user.check_password(current):
            messages.error(request, "Current password is incorrect ❌")
            return redirect("profile")

        # Same password check
        if request.user.check_password(new):
            messages.error(request, "New password cannot be same as old password ❌")
            return redirect("profile")

        # Confirm match
        if new != confirm:
            messages.error(request, "Passwords do not match ❌")
            return redirect("profile")

        # Length check
        if len(new) < 8:
            messages.error(request, "Password must be at least 8 characters ❌")
            return redirect("profile")

        # Uppercase check
        if not re.search(r'[A-Z]', new):
            messages.error(request, "Password must contain at least one uppercase letter ❌")
            return redirect("profile")

        # Number check
        if not re.search(r'[0-9]', new):
            messages.error(request, "Password must contain at least one number ❌")
            return redirect("profile")

        # Special char check
        if not re.search(r'[!@#$%^&*(),.?\":{}|<>]', new):
            messages.error(request, "Password must contain at least one special character ❌")
            return redirect("profile")

        request.user.set_password(new)
        request.user.save()

        logout(request)
        messages.success(request, "Password updated successfully 🔐 Please login again.")
        return redirect("login")

    return redirect("profile")

from django.shortcuts import render, redirect, get_object_or_404
from .models import Course, Question

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Course, Question

@login_required
def edit_course(request, course_id):
    course = get_object_or_404(Course, id=course_id)

    if request.method == "POST":
        title = request.POST.get("title")
        duration = request.POST.get("duration")

        if title and duration:
            course.title = title
            course.duration = duration
            course.save()
            return redirect("faculty_dashboard")

    return render(request, "examapp/edit_course.html", {
        "course": course
    })


@login_required
def manage_questions(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    questions = Question.objects.filter(course=course)

    return render(request, "examapp/manage_questions.html", {
        "course": course,
        "questions": questions
    })
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages


def edit_question(request, pk):
    question = get_object_or_404(Question, pk=pk)

    if request.method == "POST":

        question.question = request.POST.get("question")
        question.option1 = request.POST.get("option1")
        question.option2 = request.POST.get("option2")
        question.option3 = request.POST.get("option3")
        question.option4 = request.POST.get("option4")

        correct_value = request.POST.get("correct")

        if correct_value:   # VERY IMPORTANT
            question.correct = int(correct_value)

        question.save()
        messages.success(request, "Question Updated Successfully!")

        return redirect("manage_questions", question.course.id)

    return render(request, "examapp/edit_question.html", {"question": question})

@login_required
def delete_question(request, question_id):
    question_obj = get_object_or_404(Question, id=question_id)
    course_id = question_obj.course.id

    if request.method == "POST":
        question_obj.delete()
        messages.success(request, "Question deleted successfully!")

    return redirect("manage_questions", course_id=course_id)