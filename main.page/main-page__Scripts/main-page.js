// ۱. انتخاب المان‌های مورد نیاز
const toggleSwitch = document.querySelector('#checkbox');
const currentTheme = localStorage.getItem('theme');
const menuToggle = document.querySelector('.menu-toggle');
const hamburgerMenu = document.querySelector(".hamburger-menu");
const headerImg = document.querySelector(".header-content_image-img");
const items = document.querySelectorAll('.faq-item');


function updateThemeImage(theme) {
    if (!headerImg) return;

    headerImg.src = (theme === 'dark') ? "./main-page__pictures/header-dark.jpg" : "./main-page__pictures/header-light.png";
}

menuToggle.addEventListener('click', () => {
    // کلاس open را اضافه یا حذف می‌کند
    menuToggle.classList.toggle('open');
    hamburgerMenu.classList.toggle('hamburger-menu--active');
    
    // در اینجا می‌توانید کد باز و بسته شدن منوی کشویی اصلی را هم بنویسید
});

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


/* بخش FAQ */
items.forEach((item) => {
    item.addEventListener('toggle', () => {
        if (item.open) {
            items.forEach((otherItem) => {
                if (otherItem !== item) {
                    otherItem.open = false;
                }
            });
        }
    });
});
