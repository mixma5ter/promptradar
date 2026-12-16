import logging

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.core import signing
from django.core.cache import cache
from django.core.mail import send_mail
from django.shortcuts import redirect, render

from .forms import RegisterForm

logger = logging.getLogger(__name__)

User = get_user_model()

ACTIVATION_TIMEOUT = 60 * 60 * 24  # ссылка активации живёт сутки
REG_LIMIT = 5                      # регистраций в час с одного IP
REG_WINDOW = 60 * 60               # окно троттлинга, сек


def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    # --- Слой 2: не больше REG_LIMIT регистраций в час с одного IP ---
    ip = request.META.get("REMOTE_ADDR", "")
    reg_key = f"reg:{ip}"
    if cache.get(reg_key, 0) >= REG_LIMIT:
        messages.warning(
            request,
            "Слишком много регистраций с этого адреса. Попробуйте через час.",
        )
        return redirect("login")

    # --- Honeypot: боты заполняют скрытое поле «website», люди его не видят.
    # Молча показываем чистую форму — боту не сообщаем, что он раскрыт.
    if request.method == "POST" and request.POST.get("website"):
        return render(request, "registration/register.html", {"form": RegisterForm()})

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.email = form.cleaned_data["email"]
            user.is_active = False  # --- Слой 1: неактивен до подтверждения email ---
            user.save()

            # Считаем регистрацию в лимит по IP (после успешного сохранения)
            cache.set(reg_key, cache.get(reg_key, 0) + 1, REG_WINDOW)

            # --- Слой 1: подписанное письмо со ссылкой активации ---
            token = signing.dumps(user.pk)
            link = request.build_absolute_uri(f"/accounts/activate/{token}/")
            try:
                send_mail(
                    "Активация PromptRadar",
                    (
                        "Здравствуйте!\n\n"
                        "Вы зарегистрировались в PromptRadar. Подтвердите email, "
                        "перейдя по ссылке:\n"
                        f"{link}\n\n"
                        "Ссылка действует 24 часа. Если вы не регистрировались — "
                        "просто проигнорируйте это письмо."
                    ),
                    settings.DEFAULT_FROM_EMAIL,
                    [user.email],
                )
                messages.success(
                    request,
                    "Аккаунт создан! Мы отправили письмо со ссылкой активации. Проверьте почту.",
                )
            except Exception:
                logger.exception("Не удалось отправить письмо активации на %s", user.email)
                messages.warning(
                    request,
                    "Аккаунт создан, но письмо не отправилось. Повторите попытку входа позже "
                    "или свяжитесь с поддержкой.",
                )
            return redirect("login")
    else:
        form = RegisterForm()
    return render(request, "registration/register.html", {"form": form})


def activate(request, token):
    """Подтверждение email по подписанному токену из письма."""
    try:
        user_pk = signing.loads(token, max_age=ACTIVATION_TIMEOUT)
        user = User.objects.get(pk=user_pk)
    except (signing.SignatureExpired, signing.BadSignature, User.DoesNotExist):
        messages.error(
            request,
            "Ссылка недействительна или устарела. Зарегистрируйтесь заново.",
        )
        return redirect("register")

    if not user.is_active:
        user.is_active = True
        user.save()
        messages.success(request, "Email подтверждён! Теперь можно войти.")
    else:
        messages.info(request, "Аккаунт уже активирован — просто войдите.")
    return redirect("login")
