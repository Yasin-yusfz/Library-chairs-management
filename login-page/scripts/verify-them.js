// ========================================
// Theme & Form Manager - LibSeat Verify Identity
// ========================================

const VerifyIdentityManager = (() => {
    // ==================== DOM Elements ====================
    const toggleSwitch = document.querySelector('#checkbox');
    const bannerImage = document.querySelector('.banner__img img');
    const passwordToggles = document.querySelectorAll('.input-eye');
    const verificationInputs = document.querySelectorAll('.verification-code__input');
    
    // ==================== Constants ====================
    const THEME_KEY = 'libseat-theme';
    const DARK_THEME = 'dark';
    const LIGHT_THEME = 'light';
    
    // Image paths
    const THEME_IMAGES = {
        light: './Images/verify-identity.jpg',
        dark: './Images/verify-identity-dark.jpg'
    };

    // ==================== Theme Management ====================
    
    /**
     * تغییر عکس بنر بر اساس تم
     */
    function updateBannerImage(theme) {
        if (!bannerImage) return;
        
        const imagePath = THEME_IMAGES[theme] || THEME_IMAGES.light;
        bannerImage.src = imagePath;
    }

    /**
     * اعمال تم به صفحه
     */
    function applyTheme(theme) {
        const isDark = theme === DARK_THEME;
        
        // تغییر کلاس body
        document.body.classList.toggle('dark-theme', isDark);
        
        // تنظیم وضعیت چک‌باکس
        if (toggleSwitch) {
            toggleSwitch.checked = isDark;
        }
        
        // تغییر عکس بنر
        updateBannerImage(theme);
    }

    /**
     * ذخیره تم در localStorage
     */
    function saveTheme(theme) {
        try {
            localStorage.setItem(THEME_KEY, theme);
        } catch (error) {
            console.warn('Unable to save theme preference:', error);
        }
    }

    /**
     * دریافت تم ذخیره شده
     */
    function getSavedTheme() {
        try {
            return localStorage.getItem(THEME_KEY);
        } catch (error) {
            console.warn('Unable to load theme preference:', error);
            return null;
        }
    }

    /**
     * دریافت تم پیش‌فرض سیستم
     */
    function getSystemTheme() {
        if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
            return DARK_THEME;
        }
        return LIGHT_THEME;
    }

    /**
     * تغییر تم هنگام کلیک روی دکمه
     */
    function switchTheme(e) {
        const theme = e.target.checked ? DARK_THEME : LIGHT_THEME;
        applyTheme(theme);
        saveTheme(theme);
    }

    /**
     * همگام‌سازی تم بین تب‌های مختلف
     */
    function syncThemeAcrossTabs(e) {
        if (e.key === THEME_KEY && e.newValue) {
            applyTheme(e.newValue);
        }
    }

    /**
     * پاسخ به تغییرات تم سیستم
     */
    function handleSystemThemeChange(e) {
        if (!getSavedTheme()) {
            const theme = e.matches ? DARK_THEME : LIGHT_THEME;
            applyTheme(theme);
        }
    }

    // ==================== Password Visibility Toggle ====================
    
    /**
     * تغییر وضعیت نمایش/مخفی کردن پسورد
     */
    function togglePasswordVisibility(button) {
        const wrapper = button.closest('.form-input-wrapper');
        const input = wrapper.querySelector('.form-input');
        
        if (!input) return;
        
        // تغییر type اینپوت
        const isPassword = input.type === 'password';
        input.type = isPassword ? 'text' : 'password';
        
        // تغییر کلاس دکمه
        button.classList.toggle('is-visible', isPassword);
        
        // تغییر aria-label
        button.setAttribute(
            'aria-label',
            isPassword ? 'مخفی کردن رمز عبور' : 'نمایش رمز عبور'
        );
    }

    /**
     * راه‌اندازی دکمه‌های نمایش پسورد
     */
    function initPasswordToggles() {
        passwordToggles.forEach(button => {
            button.addEventListener('click', (e) => {
                e.preventDefault();
                togglePasswordVisibility(button);
            });
        });
    }

    // ==================== OTP Input Handling ====================
    
    /**
     * مدیریت ورودی اعداد در کد تایید
     */
    function handleOTPInput(e) {
        const input = e.target;
        const value = input.value;
        
        // فقط اعداد مجاز هستند
        if (!/^\d*$/.test(value)) {
            input.value = value.replace(/\D/g, '');
            return;
        }
        
        // اگر عدد وارد شد، به اینپوت بعدی برو
        if (value.length === 1) {
            input.classList.add('filled');
            const nextInput = input.closest('.verification-code').querySelector(
                `[data-index="${parseInt(input.dataset.index) + 1}"]`
            );
            if (nextInput) {
                nextInput.focus();
            }
        }
    }

    /**
     * مدیریت کلید Backspace در کد تایید
     */
    function handleOTPKeydown(e) {
        const input = e.target;
        
        if (e.key === 'Backspace' && !input.value) {
            // اگر اینپوت خالی بود، به اینپوت قبلی برو
            const prevInput = input.closest('.verification-code').querySelector(
                `[data-index="${parseInt(input.dataset.index) - 1}"]`
            );
            if (prevInput) {
                prevInput.focus();
                prevInput.value = '';
                prevInput.classList.remove('filled');
            }
        } else if (e.key === 'Backspace' && input.value) {
            // اگر مقدار داشت، کلاس filled رو حذف کن
            input.classList.remove('filled');
        }
    }

    /**
     * مدیریت Paste در کد تایید
     */
    function handleOTPPaste(e) {
        e.preventDefault();
        const pastedData = e.clipboardData.getData('text');
        const digits = pastedData.replace(/\D/g, '').split('').slice(0, 6);
        
        verificationInputs.forEach((input, index) => {
            if (digits[index]) {
                input.value = digits[index];
                input.classList.add('filled');
            }
        });
        
        // فوکوس به آخرین اینپوت پر شده
        const lastFilledIndex = Math.min(digits.length - 1, 5);
        verificationInputs[lastFilledIndex]?.focus();
    }

    /**
     * راه‌اندازی اینپوت‌های کد تایید
     */
    function initOTPInputs() {
        verificationInputs.forEach(input => {
            input.addEventListener('input', handleOTPInput);
            input.addEventListener('keydown', handleOTPKeydown);
            input.addEventListener('paste', handleOTPPaste);
            
            // فوکوس روی اولین اینپوت خالی
            input.addEventListener('click', () => {
                if (!input.value) {
                    const firstEmpty = Array.from(verificationInputs).find(inp => !inp.value);
                    if (firstEmpty && firstEmpty !== input) {
                        firstEmpty.focus();
                    }
                }
            });
        });
        
        // فوکوس اولیه روی اولین اینپوت
        if (verificationInputs[0]) {
            verificationInputs[0].focus();
        }
    }

    // ==================== Initialization ====================
    
    /**
     * راه‌اندازی مدیریت تم
     */
    function initTheme() {
        if (!toggleSwitch) {
            console.warn('Theme toggle switch not found');
            return;
        }

        // دریافت تم (ذخیره شده یا پیش‌فرض سیستم)
        const savedTheme = getSavedTheme();
        const initialTheme = savedTheme || getSystemTheme();
        
        // اعمال تم اولیه
        applyTheme(initialTheme);

        // افزودن event listener به دکمه تغییر تم
        toggleSwitch.addEventListener('change', switchTheme);

        // همگام‌سازی بین تب‌ها
        window.addEventListener('storage', syncThemeAcrossTabs);

        // گوش دادن به تغییرات تم سیستم
        if (window.matchMedia) {
            const systemThemeQuery = window.matchMedia('(prefers-color-scheme: dark)');
            
            if (systemThemeQuery.addListener) {
                systemThemeQuery.addListener(handleSystemThemeChange);
            } else {
                systemThemeQuery.addEventListener('change', handleSystemThemeChange);
            }
        }

        console.log('✅ Theme Manager initialized');
    }

    /**
     * راه‌اندازی اولیه کامل
     */
    function init() {
        initTheme();
        initPasswordToggles();
        initOTPInputs();
        
        console.log('✅ Verify Identity Manager initialized');
    }

    // ==================== Public API ====================
    return {
        init,
        applyTheme,
        getCurrentTheme: () => document.body.classList.contains('dark-theme') ? DARK_THEME : LIGHT_THEME
    };
})();

// ========================================
// Initialize on DOM Ready
// ========================================
document.addEventListener('DOMContentLoaded', () => {
    VerifyIdentityManager.init();
});
