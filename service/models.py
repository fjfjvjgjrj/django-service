from django.db import models
from django.contrib.auth.models import User
from django.conf import  settings


class Application(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField()
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='applications'
    )
    status_choices = [
        ('New', 'new'),
        ('In_progress', 'in_progress'),
        ('Done', 'done'),
        ('Rejected', 'rejected'),]
    status = models.CharField(max_length=20, choices=status_choices, default='New')

    priority_choices = [
        ('Low', 'low'),
        ('Medium', 'medium'),
        ('High', 'high'),
    ]
    priority = models.CharField(max_length=10, choices=priority_choices, default='Medium' )
    staff_note = models.TextField(blank=True, null=True, help_text="Для записів staff")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    def __str__(self):
        return  self.title



class ApplicationMessage(models.Model):
    application = models.ForeignKey(
        Application,
        on_delete=models.CASCADE,
        related_name='messages'
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
    )
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Message by {self.author} in {self.application.pk}'


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    bio = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.user.username}'s profile"







