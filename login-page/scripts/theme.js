const toggleSwitch = document.querySelector('#checkbox');
const currentTheme = localStorage.getItem('theme');
const loginBanner = document.querySelector(".login-banner__img-img");


function updateThemeImage(theme) {
    if (!loginBanner) return;

    loginBanner.src = (theme === 'dark') ? "./Images/login-banner-dark.png" : "./Images/login-banner.jpg";
}


// ۲. بررسی اینکه آیا قبلاً تمی در حافظه ذخیره شده است یا خیر
if (currentTheme) {
    document.documentElement.setAttribute('data-theme', currentTheme);
    updateThemeImage(currentTheme);

    // اگر تم ذخیره شده دارک بود، چک‌باکس را تیک بزن که دکمه هم در حالت دارک بماند
    if (currentTheme === 'dark') {
        toggleSwitch.checked = true;
    }
}

// ۳. عملکرد دکمه هنگام کلیک
function switchTheme(e) {
    if (e.target.checked) {
        // حالت تیره
        document.documentElement.setAttribute('data-theme', 'dark');
        localStorage.setItem('theme', 'dark'); // ذخیره در حافظه
        updateThemeImage('dark');
    } else {
        // حالت روشن
        document.documentElement.setAttribute('data-theme', 'light');
        localStorage.setItem('theme', 'light'); // ذخیره در حافظه
        updateThemeImage('light');
    }    
}

// ۴. گوش دادن به تغییرات دکمه
toggleSwitch.addEventListener('change', switchTheme, false);



