from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import login
from pyexpat.errors import messages

from .forms import ApplicationForm, RegistrationForm, StaffApplicationForm, ApplicationMessageForm
from django.views.generic import ListView
from django.contrib.auth.mixins import LoginRequiredMixin
from .mixins import StaffRequiredMixin
from .models import  Application, ApplicationMessage
from django.conf import settings
from django.core.mail import send_mail
from django.core.mail import EmailMultiAlternatives
from django.urls import reverse
from django.contrib import messages



@login_required
def home(request):
    return render(request, 'home.html')

def base_view(request):
    return render(request, 'base.html')


@login_required
def create_application(request):
    if request.method == 'POST':
        form = ApplicationForm(request.POST)
        if form.is_valid():
            application = form.save(commit=False)
            application.author = request.user
            application.save()
            return redirect('create_application')
    else:
        form = ApplicationForm()

    return render(request, 'service/create_application.html', {'form': form})


def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = RegistrationForm()

    return render(request, 'register.html', {'form': form})

class StaffDashboardView(LoginRequiredMixin, StaffRequiredMixin, ListView):
    model = Application
    template_name = 'service/staff_dashboard.html'
    context_object_name = 'applications'
    ordering = ['-id']

    def get_queryset(self):
        queryset = super().get_queryset()
        status_filter = self.request.GET.get('status')
        if status_filter in dict(Application.status_choices).keys():
            queryset = queryset.filter(status=status_filter)
        return queryset


def staff_check(user):
    return user.is_staff


@login_required
@user_passes_test(staff_check)
def staff_edit_application(request, pk):
    application = get_object_or_404(Application, pk=pk)

    old_status = application.status

    if request.method == "POST":
        form = StaffApplicationForm(request.POST, instance=application)

        if form.is_valid():
            updated_app = form.save(commit=False)

            if old_status != updated_app.status and updated_app.status in ["In_progress", "Done", 'Rejected']:

                subject = "Статус вашої заявки змінено"

                message = (
                    f"Вітаємо!\n\n"
                    f"Статус вашої заявки №{application.pk} "
                    f"\"{application.title}\" було змінено.\n\n"
                    f"Новий статус: {updated_app.get_status_display()}\n\n"
                    f"Дякуємо за використання нашого сервісу."
                )

                if updated_app.status == "In_progress":
                    subject = "Ваша заявка взята в роботу"
                    status_text = "Вашу заявку взято в роботу."
                    color = "#0d6efd"

                elif updated_app.status == "Done":
                    subject = "Вашу заявку виконано"
                    status_text = "Раді повідомити, що вашу заявку виконано."
                    color = "#198754"

                elif updated_app.status == "Rejected":
                    subject = "Заявку відхилено"
                    status_text = "На жаль, вашу заявку було відхилено."
                    color = "#dc3545"


                application_url = request.build_absolute_uri(
                    reverse("application_detail", args=[application.pk])
                )


                html_content = f"""
                <html>
                <body style="font-family: Arial, sans-serif;">

                <h2>{status_text}</h2>

                <p><strong>Заявка №{application.pk}</strong></p>
                <p>Назва: {application.title}</p>
                <p>Новий статус: <strong>{updated_app.get_status_display()}</strong></p>

                <br>

                <a href="{application_url}" 
                   style="
                       background-color: {color};
                       color: white;
                       padding: 10px 20px;
                       text-decoration: none;
                       border-radius: 5px;
                       display: inline-block;">
                   Перейти до заявки
                </a>

                <br><br>

                <p>Дякуємо за використання нашого сервісу!</p>

                </body>
                </html>
                """

                text_content = f"""
                {status_text}

                Заявка №{application.pk}
                Назва: {application.title}
                Новий статус: {updated_app.get_status_display()}

                Переглянути: {application_url}
                """


                email = EmailMultiAlternatives(
                    subject=subject,
                    body=text_content,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    to=[application.author.email],
                )

                email.attach_alternative(html_content, "text/html")
                email.send()

            updated_app.save()
            return redirect("staff_dashboard")

    else:
        form = StaffApplicationForm(instance=application)

    return render(request, "service/staff_edit_application.html", {
        "form": form,
        "application": application,
    })




@login_required
def application_detail(request, pk):
    application = get_object_or_404(Application, pk=pk)

    if request.user != application.author and not request.user.is_staff:
        return redirect("home")

    if request.method == "POST":
        form = ApplicationMessageForm(request.POST)
        if form.is_valid():
            message = form.save(commit=False)
            message.application = application
            message.author = request.user
            message.save()
            return redirect("application_detail", pk=pk)
    else:
        form = ApplicationMessageForm()

    messages = application.messages.all()

    return render(request, "service/application_detail.html", {
        "application": application,
        "messages": messages,
        "form": form
    })



#___________________________________________________________________________


from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .forms import UserUpdateForm, ProfileUpdateForm
from .models import Profile



@login_required
def profile_edit(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)

        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            messages.success(request, "Ваш профіль успішно оновлено!")
            return redirect('profile_edit')
        else:
            for field, errors in u_form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")

    else:
        u_form = UserUpdateForm(instance=request.user)
        p_form = ProfileUpdateForm(instance=profile)

    return render(request, 'service/profile_edit.html', {
        'u_form': u_form,
        'p_form': p_form
    })