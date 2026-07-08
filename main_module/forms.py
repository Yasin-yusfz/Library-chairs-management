from django import forms
from .models import User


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
                "فقط یکی از گزینه‌ها را وارد کنید."
            )

        return cleaned_data


# ======================================
# فرم پایه
# ======================================

class SignupBaseForm(forms.Form):

    fullname = forms.CharField(max_length=100)

    email = forms.EmailField()

    password = forms.CharField(
        widget=forms.PasswordInput
    )

    confirm_password = forms.CharField(
        widget=forms.PasswordInput
    )

    def clean_email(self):

        email = self.cleaned_data["email"]

        if User.objects.filter(email=email).exists():
            raise forms.ValidationError(
                "این ایمیل قبلاً ثبت شده است."
            )

        return email

    def clean(self):

        cleaned_data = super().clean()

        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password != confirm_password:
            raise forms.ValidationError(
                "رمز عبور و تکرار آن یکسان نیست."
            )

        return cleaned_data


# ======================================
# فرم ادمین
# ======================================

class AdminSignupForm(SignupBaseForm):

    personnel_id = forms.CharField(
        max_length=50
    )

    def clean_personnel_id(self):

        personnel_id = self.cleaned_data["personnel_id"]

        if User.objects.filter(
                username=personnel_id
        ).exists():

            raise forms.ValidationError(
                "این شماره پرسنلی قبلاً ثبت شده است."
            )

        return personnel_id


# ======================================
# فرم دانشجو
# ======================================

class StudentSignupForm(SignupBaseForm):

    student_id = forms.IntegerField()

    def clean_student_id(self):

        student_id = self.cleaned_data["student_id"]

        if User.objects.filter(
                student_id=student_id
        ).exists():

            raise forms.ValidationError(
                "این شماره دانشجویی قبلاً ثبت شده است."
            )

        return student_id