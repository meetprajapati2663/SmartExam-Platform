from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


# ================= PROFILE =================
class Profile(models.Model):
    ROLE_CHOICES = (
        ('student', 'Student'),
        ('faculty', 'Faculty'),
    )

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')
    photo = models.ImageField(upload_to='profile_photos/', null=True, blank=True)

    def __str__(self):
        return f"{self.user.username} - {self.role}"


# ================= COURSE =================
class Course(models.Model):
    title = models.CharField(max_length=200)
    duration = models.IntegerField(help_text="Duration in minutes")
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name="courses")
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.title


# ================= QUESTION =================
class Question(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="questions")
    question = models.TextField()

    option1 = models.CharField(max_length=200)
    option2 = models.CharField(max_length=200)
    option3 = models.CharField(max_length=200)
    option4 = models.CharField(max_length=200)

    correct = models.IntegerField(help_text="Correct option number (1-4)")

    def __str__(self):
        return f"{self.course.title} - Question"


# ================= RESULT =================
class Result(models.Model):
    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="results"
    )
    course = models.ForeignKey(
        "Course",
        on_delete=models.CASCADE,
        related_name="results"
    )
    score = models.IntegerField()
    total = models.IntegerField()

    date_taken = models.DateTimeField(default=timezone.now)

    def percentage(self):
        if self.total > 0:
            return (self.score / self.total) * 100
        return 0

    def __str__(self):
        return f"{self.student.username} - {self.course.title}"