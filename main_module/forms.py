from django import forms
from django.contrib.auth.forms import AuthenticationForm


class LoginForm(forms.Form):
    studentId = forms.IntegerField(
        required=False,
        label="شماره دانشجویی"
    )

    adminId = forms.CharField(
        required=False,
        max_length=150,
        label="نام کاربری ادمین"
    )

    password = forms.CharField(
        widget=forms.PasswordInput,
        label="رمز عبور"
    )

    def clean(self):
        cleaned_data = super().clean()

        student_id = cleaned_data.get("studentId")
        admin_id = cleaned_data.get("adminId")

        if not student_id and not admin_id:
            raise forms.ValidationError(
                "شماره دانشجویی یا نام کاربری ادمین را وارد کنید."
            )
            
        if student_id and admin_id:
          raise forms.ValidationError(
            "فقط یکی از گزینه‌ها را وارد کنید (دانشجو یا ادمین)."
        )


        return cleaned_data

