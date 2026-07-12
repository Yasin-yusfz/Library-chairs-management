const toggleSwitch = document.querySelector('#checkbox');
const currentTheme = localStorage.getItem('theme');
const menuToggle = document.querySelector('.menu-toggle');
const hamburgerMenu = document.querySelector(".hamburger-menu");
const filterTimeBtns = document.querySelectorAll(".fliterTime-btn");
const mobileFiltersBtn = document.querySelector(".mobileFilters-btn");
const mobileMenuCloseBtn = document.querySelector(".mobileFilters-menu__head-closeBtn");
const mobileMenuSubmitBtn = document.querySelector(".mobileFilters-menu__submitBtn");
const backDrop = document.querySelector(".backDrop");
const mobileFiltersMenu = document.querySelector(".mobileFilters-menu");
const seats = document.querySelectorAll(".seat");
const reservationMenu = document.querySelector(".reservation_menu");
const reservationMenuCloseBtn = document.querySelector(".reservation_menu__closeBtn");





const resMenu = document.querySelector('.reservation_menu');
const bDrop = document.querySelector('.backDrop');



menuToggle.addEventListener('click', () => {
    menuToggle.classList.toggle('open');
    hamburgerMenu.classList.toggle('hamburger-menu--active');
    backDrop.classList.toggle("backDrop--show");

});

// ۲. بررسی اینکه آیا قبلاً تمی در حافظه ذخیره شده است یا خیر
if (currentTheme) {
    document.documentElement.setAttribute('data-theme', currentTheme);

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
    } else {
        // حالت روشن
        document.documentElement.setAttribute('data-theme', 'light');
        localStorage.setItem('theme', 'light'); // ذخیره در حافظه
    }
}

// ۴. گوش دادن به تغییرات دکمه
toggleSwitch.addEventListener('change', switchTheme, false);


// دکمه‌های امروز/فردا الان لینک هستن و با کلیک، خودِ صفحه با پارامتر day ری‌لود می‌شه
// (نگاه کنید به context متغیر active_day تو views.py) — پس نیازی به toggle دستی کلاس‌ها نیست.

//تنظیم حالت اکتیو برای دکمه های فیلتر بر اساس زمان
filterTimeBtns.forEach(filterTimeBtn => {
    filterTimeBtn.addEventListener("click",()=>{
        filterTimeBtns.forEach(timeBtn => {
            if(timeBtn.classList.contains("fliterTime-btn--active")){
                timeBtn.classList.remove("fliterTime-btn--active");
            }
        })
        filterTimeBtn.classList.add("fliterTime-btn--active");
    })
})



//پیاده سازی منوی فیلترها در تبلت و موبایل



mobileFiltersBtn.addEventListener("click",()=>{
    backDrop.classList.add("backDrop--show");
    mobileFiltersMenu.classList.add("mobileFilters-menu--show");
})

mobileMenuCloseBtn.addEventListener("click",()=>{
    mobileFiltersMenu.classList.remove("mobileFilters-menu--show");
    backDrop.classList.remove("backDrop--show");
})

mobileMenuSubmitBtn.addEventListener("click",()=>{
    mobileFiltersMenu.classList.remove("mobileFilters-menu--show");
    backDrop.classList.remove("backDrop--show");
})

seats.forEach(seat => {
    // seat.addEventListener("click",()=>{
    //     backDrop.classList.add("backDrop--show");
    //     reservationMenu.classList.add("reservation_menu--show");
    // })



    seat.addEventListener("click", function() {
        // ۱. گرفتن متن صندلی کلیک شده (مثلاً "G9")
        const seatText = this.textContent.trim();

        // ۲. تفکیک ردیف و شماره صندلی
        const rowName = seatText.charAt(0);
        const seatNumber = seatText.substring(1);

        // ۳. پیدا کردن فیلتر فعال روز (امروز یا فردا)
        let dayType = "today";
        let dayText = "امروز";

        // کلاس درست دکمه‌های فیلتر روز، fliterDate-btn--active است (نه fliterStatus)
        const activeDayBtn = document.querySelector('.fliterDate-btn--active');
        if (activeDayBtn && activeDayBtn.id === "tomorrow") {
            dayType = "tomorrow";
            dayText = "فردا";
        }

        // محاسبه تاریخ واقعی امروز/فردا به فرمت YYYY-MM-DD برای ارسال به جنگو
        const targetDate = new Date();
        if (dayType === "tomorrow") {
            targetDate.setDate(targetDate.getDate() + 1);
        }
        const isoDate = targetDate.toISOString().split("T")[0];

        // ۴. مقداردهی به اینپوت‌های مخفی فرم جهت ارسال به جنگو
        const hiddenRowInput = document.getElementById("hiddenSeatRow");
        const hiddenNumberInput = document.getElementById("hiddenSeatNumber");
        const hiddenDayTypeInput = document.getElementById("hiddenDayType");
        const hiddenDateInput = document.getElementById("hiddenReservationDate");

        if (hiddenRowInput) hiddenRowInput.value = rowName;
        if (hiddenNumberInput) hiddenNumberInput.value = seatNumber;
        if (hiddenDayTypeInput) hiddenDayTypeInput.value = dayType;
        if (hiddenDateInput) hiddenDateInput.value = isoDate;

        // ۵. تغییر متن نمایشی صندلی و تاریخ در منو
        const menuSeatTitle = document.getElementById("displaySeatLabel");
        const menuDateTitle = document.getElementById("displayReservationDate");

        if (menuSeatTitle) menuSeatTitle.textContent = seatText;
        if (menuDateTitle) menuDateTitle.textContent = dayText;

        // ۶. هماهنگ کردن select بازه زمانی با دکمه فیلتر زمانی که در حال حاضر فعال است
        const activeTimeBtn = document.querySelector('.fliterTime-btn--active');
        const timeSelect = document.getElementById("timeSlotSelect");
        if (activeTimeBtn && timeSelect) {
            const activeTimeValue = activeTimeBtn.textContent.trim(); // مثلا "8-10"
            const matchingOption = Array.from(timeSelect.options).some(opt => opt.value === activeTimeValue);
            if (matchingOption) {
                timeSelect.value = activeTimeValue;
            }
        }

        // ۷. باز کردن منو و نمایش بک‌دراپ (تغییر کلاس‌ها بر اساس استایل اصلی شما)
        if (bDrop) bDrop.classList.add("backDrop--show");
        if (resMenu) resMenu.classList.add("reservation_menu--show");
    });
})


reservationMenuCloseBtn.addEventListener("click",(e)=>{
    e.preventDefault();
    reservationMenu.classList.remove("reservation_menu--show");
    backDrop.classList.remove("backDrop--show");
})