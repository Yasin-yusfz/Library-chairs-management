from django import forms
from .models import User
import re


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
        label="رمز عبور",
        error_messages={
            "required": "رمز عبور را وارد کنید"
        }
    )

    def clean(self):
        cleaned_data = super().clean()

        student_id = cleaned_data.get("studentId")
        admin_id = cleaned_data.get("adminId")

        if not student_id and not admin_id:
            raise forms.ValidationError(
                "شماره دانشجویی یا نام کاربری ادمین را وارد کنید"
            )

        if student_id and admin_id:
            raise forms.ValidationError(
                "فقط یکی از گزینه‌ها را وارد کنید"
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
                "این ایمیل قبلاً ثبت شده است"
            )

        return email
    
    def clean_password(self):

     password = self.cleaned_data["password"]

     if len(password) < 8:
        raise forms.ValidationError(
            "رمز عبور باید حداقل ۸ کاراکتر باشد."
        )

     if not re.search(r"[A-Z]", password):
        raise forms.ValidationError(
            "رمز عبور باید حداقل یک حرف بزرگ انگلیسی داشته باشد."
        )

     if not re.search(r"[a-z]", password):
        raise forms.ValidationError(
            "رمز عبور باید حداقل یک حرف کوچک انگلیسی داشته باشد."
        )

     if not re.search(r"\d", password):
        raise forms.ValidationError(
            "رمز عبور باید حداقل یک عدد داشته باشد."
        )

     return password

    def clean(self):

        cleaned_data = super().clean()

        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', "رمز عبور و تکرار آن یکسان نیست")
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
                "این شماره پرسنلی قبلاً ثبت شده است"
            )

        return personnel_id


# ======================================
# فرم دانشجو
# ======================================

class StudentSignupForm(SignupBaseForm):

    student_id = forms.CharField(max_length=9, label="شماره دانشجویی" )


    def clean_student_id(self):

        student_id = self.cleaned_data["student_id"]

        # فقط عدد
        if not student_id.isdigit():
            raise forms.ValidationError(
                "شماره دانشجویی باید فقط شامل عدد باشد"
            )
            
        # دقیقا ۹ رقم
        if len(student_id) != 9:
            raise forms.ValidationError(
                "شماره دانشجویی باید ۹ رقم باشد"
            )
            
        # جلوگیری از صفرهای غیرواقعی
        if student_id.startswith("0"):
            raise forms.ValidationError(
                "شماره دانشجویی معتبر نیست"
            )
 
        if User.objects.filter(
                student_id=int(student_id)
        ).exists():

            raise forms.ValidationError(
                "این شماره دانشجویی قبلاً ثبت شده است"
            )

        return int(student_id)


#=====================================
#  فرم بازیابی رمز عبور دانشجو
#=====================================

class ForgotPasswordForm(forms.Form):

    student_id = forms.IntegerField(
        label="شماره دانشجویی"
    )

    phone_number = forms.CharField(
        max_length=11,
        label="شماره موبایل"
    )

    def clean_student_id(self):

        student_id = self.cleaned_data["student_id"]

        if not User.objects.filter(
            student_id=student_id
        ).exists():

            raise forms.ValidationError(
                "دانشجویی با این شماره دانشجویی یافت نشد"
            )

        return student_id
    
    def clean_phone_number(self):
        
        phone = self.cleaned_data["phone_number"]
        
        if not phone.isdigit():
            raise forms.ValidationError(
                "شماره موبایل باید فقط عدد باشد"
            )
        
        if len(phone) != 11:
            raise forms.ValidationError(
                "شماره موبایل باید ۱۱ رقم باشد"
            )

        if not phone.startswith("09"):
            raise forms.ValidationError(
                "شماره موبایل معتبر نیست"
            )
            
        return phone
    
    
#=====================================
#  فرم بازیابی رمز عبور ادمین
#=====================================

class AdminForgotPasswordForm(forms.Form):

    username = forms.CharField(
        label="نام کاربری"
    )

    phone_number = forms.CharField(
        max_length=11,
        label="شماره موبایل"
    )

    def clean_username(self):

        username = self.cleaned_data["username"]

        user = User.objects.filter(username=username).first()

        if user is None:
            raise forms.ValidationError(
                       "ادمینی با این نام کاربری یافت نشد."
            )

        if not user.is_staff or not user.is_active:
            raise forms.ValidationError(
                       "حساب کاربری شما هنوز توسط مدیر سیستم تایید نشده است."
            )

        return username

    def clean_phone_number(self):

        phone = self.cleaned_data["phone_number"]

        if not phone.isdigit():
            raise forms.ValidationError(
                "شماره موبایل باید فقط عدد باشد."
            )

        if len(phone) != 11:
            raise forms.ValidationError(
                "شماره موبایل باید ۱۱ رقم باشد."
            )

        if not phone.startswith("09"):
            raise forms.ValidationError(
                "شماره موبایل معتبر نیست."
            )

        return phone
    
#=======================================
#  فرم تغییر رمز عبور
#=======================================

class ResetPasswordForm(forms.Form):

    verification_code = forms.CharField(
        max_length=6,
        min_length=6,
        label="کد تایید"
    )

    password = forms.CharField(
        widget=forms.PasswordInput,
        label="رمز عبور جدید"
    )

    confirm_password = forms.CharField(
        widget=forms.PasswordInput,
        label="تکرار رمز عبور جدید"
    )
    
    def clean_verification_code(self):
        code = self.cleaned_data.get("verification_code")

        if not code.isdigit():
            raise forms.ValidationError(
                 "کد تایید باید فقط عدد باشد "
            )
        return code

    def clean(self):

        cleaned_data = super().clean()

        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', "رمز عبور و تکرار آن یکسان نیست")

        return cleaned_data
    
    def clean_password(self):

     password = self.cleaned_data["password"]

     if len(password) < 8:
        raise forms.ValidationError(
            "رمز عبور باید حداقل ۸ کاراکتر باشد."
        )

     if not re.search(r"[A-Z]", password):
        raise forms.ValidationError(
            "رمز عبور باید حداقل یک حرف بزرگ انگلیسی داشته باشد."
        )

     if not re.search(r"[a-z]", password):
        raise forms.ValidationError(
            "رمز عبور باید حداقل یک حرف کوچک انگلیسی داشته باشد."
        )

     if not re.search(r"\d", password):
        raise forms.ValidationError(
            "رمز عبور باید حداقل یک عدد داشته باشد."
        )

     return password