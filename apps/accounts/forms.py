from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

User = get_user_model()


class RegisterForm(UserCreationForm):
    """Регистрация по email-логину. Скрытое поле website — honeypot против ботов."""

    email = forms.EmailField(
        label="Email",
        help_text="На него придёт письмо со ссылкой активации аккаунта.",
    )
    website = forms.CharField(required=False, widget=forms.HiddenInput)  # honeypot

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Логин"
        self.fields["password1"].label = "Пароль"
        self.fields["password2"].label = "Повторите пароль"

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        # В базовой модели User поле email не уникальное — проверяем сами.
        # is_active=True, чтобы заблокировать повторный ввод для «зависшего» аккаунта.
        if User.objects.filter(email__iexact=email, is_active=True).exists():
            raise forms.ValidationError("Этот email уже зарегистрирован.")
        return email
