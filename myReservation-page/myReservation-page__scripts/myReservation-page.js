const toggleSwitch = document.querySelector('#checkbox');
const currentTheme = localStorage.getItem('theme');
const menuToggle = document.querySelector('.menu-toggle');
const hamburgerMenu = document.querySelector(".hamburger-menu");
const backDrop = document.querySelector(".backDrop");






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



/*==================================================================
====================================================================
====================================================================*/

/* =========================================================
   رزرو های من — منطق رندر جدول/کارت، فیلتر و لغو رزرو
   =========================================================
   نکته‌ی یکپارچه‌سازی:
   - آرایه‌ی MOCK_RESERVATIONS را با دیتای واقعی (خروجی API خودتان) جایگزین کنید،
     یا مستقیماً از تابع loadReservations(data) برای تزریق دیتا استفاده کنید.
   - برای اتصال به سرور، در تابع cancelReservationRequest() فراخوانی fetch/axios
     مربوط به بک‌اند خودتان را جایگزین شبیه‌سازی setTimeout کنید.
========================================================= */

(function () {
    'use strict';
  
    /* ---------------- دیتای نمونه (مطابق عکس ارسالی) ---------------- */
    const MOCK_RESERVATIONS = [
      { id: 1, seat: 'A12', library: 'کتابخانه مرکزی', date: '۱۴۰۳ اردیبهشت ۲۸', time: '10:00 - 12:00', status: 'active' },
      { id: 2, seat: 'A12', library: 'کتابخانه مرکزی', date: '۱۴۰۳ اردیبهشت ۲۸', time: '12:00 - 14:00', status: 'active' },
      { id: 3, seat: 'B2',  library: 'کتابخانه مرکزی', date: '۱۴۰۳ خرداد ۲۸',    time: '10:00 - 12:00', status: 'done' },
      { id: 4, seat: 'C3',  library: 'کتابخانه مرکزی', date: '۱۴۰۳ شهریور ۱',   time: '10:00 - 12:00', status: 'noshow' },
      { id: 5, seat: 'A3',  library: 'کتابخانه مرکزی', date: '۱۴۰۳ مرداد ۱۰',   time: '10:00 - 12:00', status: 'cancel-user' },
      { id: 6, seat: 'F4',  library: 'کتابخانه مرکزی', date: '۱۴۰۳ مرداد ۷',    time: '10:00 - 12:00', status: 'cancel-lib' }
    ];
  
    /* ---------------- تنظیمات وضعیت‌ها ---------------- */
    const STATUS_META = {
      'active':      { label: 'فعال',                 badgeClass: 'badge--active' },
      'done':        { label: 'انجام شده',             badgeClass: 'badge--done' },
      'noshow':      { label: 'عدم حضور',              badgeClass: 'badge--noshow' },
      'cancel-user': { label: 'لغو توسط کاربر',        badgeClass: 'badge--cancel-user' },
      'cancel-lib':  { label: 'لغو توسط کتابخانه',     badgeClass: 'badge--cancel-lib' }
    };
  
    // هر فیلتر به چند وضعیت واقعی نگاشت می‌شود
    const FILTER_MAP = {
      all:       null,
      active:    ['active'],
      done:      ['done'],
      cancelled: ['cancel-user', 'cancel-lib'],
      noshow:    ['noshow']
    };
  
    const ICON_CALENDAR =
      '<svg width="14" height="14" viewBox="0 0 24 24" fill="none"><rect x="3.5" y="5.5" width="17" height="15" rx="2.2" stroke="currentColor" stroke-width="1.6"/><path d="M3.5 9.8h17M8 3.2v3.4M16 3.2v3.4" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>';
    const ICON_CLOCK =
      '<svg width="14" height="14" viewBox="0 0 24 24" fill="none"><circle cx="12" cy="12" r="8.4" stroke="currentColor" stroke-width="1.6"/><path d="M12 7.6V12l3 2" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>';
    const ICON_LIBRARY =
      '<svg width="14" height="14" viewBox="0 0 24 24" fill="none"><path d="M4 20V6.5L12 3l8 3.5V20" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><path d="M4 20h16M9 20v-6h6v6" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>';
  
    /* ---------------- وضعیت اپلیکیشن ---------------- */
    let reservations = [];
    let currentFilter = 'all';
    let pendingCancelId = null;
  
    /* ---------------- عناصر DOM ---------------- */
    const tableBody   = document.getElementById('table-body');
    const cardList    = document.getElementById('card-list');
    const tableEmpty  = document.getElementById('table-empty');
    const cardEmpty   = document.getElementById('card-empty');
    const filterChips = document.querySelectorAll('.filter-chip');
  
    const confirmOverlay  = document.getElementById('confirm-overlay');
    const confirmCloseBtn = document.getElementById('confirm-close');
    const confirmCancelBtn= document.getElementById('confirm-cancel-btn');
    const confirmOkBtn    = document.getElementById('confirm-ok-btn');
  
    const successOverlay  = document.getElementById('success-overlay');
    const successCloseBtn = document.getElementById('success-close');
    const successOkBtn    = document.getElementById('success-ok-btn');
  
    /* ---------------- توابع کمکی ---------------- */
    function escapeHtml(str) {
      return String(str).replace(/[&<>"']/g, (c) => ({
        '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
      }[c]));
    }
  
    function getFilteredReservations() {
      const allowed = FILTER_MAP[currentFilter];
      if (!allowed) return reservations;
      return reservations.filter((r) => allowed.includes(r.status));
    }
  
    function badgeHtml(status) {
      const meta = STATUS_META[status];
      if (!meta) return '';
      return `<span class="badge ${meta.badgeClass}">${meta.label}</span>`;
    }
  
    /* ---------------- رندر جدول دسکتاپ ---------------- */
    function renderTable(list) {
      if (!list.length) {
        tableBody.innerHTML = '';
        tableEmpty.hidden = false;
        return;
      }
      tableEmpty.hidden = true;
  
      tableBody.innerHTML = list.map((r) => `
        <tr data-id="${r.id}">
          <td class="cell-seat">${escapeHtml(r.seat)}</td>
          <td class="cell-library">${escapeHtml(r.library)}</td>
          <td>
            <span class="cell-datetime">${ICON_CALENDAR}${escapeHtml(r.date)}</span>
          </td>
          <td>
            <span class="cell-datetime">${ICON_CLOCK}${escapeHtml(r.time)}</span>
          </td>
          <td>${badgeHtml(r.status)}</td>
          <td class="col-actions">
            ${r.status === 'active'
              ? `<button class="btn btn-cancel-res" data-cancel-id="${r.id}">لغو رزرو</button>`
              : `<span class="dash">—</span>`}
          </td>
        </tr>
      `).join('');
    }
  
    /* ---------------- رندر کارت‌های موبایل ---------------- */
    function renderCards(list) {
      if (!list.length) {
        cardList.innerHTML = '';
        cardEmpty.hidden = false;
        return;
      }
      cardEmpty.hidden = true;
  
      cardList.innerHTML = list.map((r) => `
        <div class="res-card" data-id="${r.id}" data-status="${r.status}">
          <div class="res-card-top">
            ${badgeHtml(r.status)}
            <span class="res-card-seat">${escapeHtml(r.seat)}</span>
          </div>
          <div class="res-card-row">${ICON_LIBRARY}${escapeHtml(r.library)}</div>
          <div class="res-card-row">${ICON_CALENDAR}${escapeHtml(r.date)}&nbsp;&nbsp;${ICON_CLOCK}${escapeHtml(r.time)}</div>
          ${r.status === 'active'
            ? `<button class="btn btn-cancel-res" data-cancel-id="${r.id}">لغو رزرو</button>`
            : ''}
        </div>
      `).join('');
    }
  
    function renderAll() {
      const list = getFilteredReservations();
      renderTable(list);
      renderCards(list);
    }
  
    /* ---------------- فیلتر ---------------- */
    filterChips.forEach((chip) => {
      chip.addEventListener('click', () => {
        filterChips.forEach((c) => {
          c.classList.remove('is-active');
          c.setAttribute('aria-selected', 'false');
        });
        chip.classList.add('is-active');
        chip.setAttribute('aria-selected', 'true');
        currentFilter = chip.dataset.filter;
        renderAll();
      });
    });
  
    /* ---------------- کلیک روی «لغو رزرو» (تفویض رویداد) ---------------- */
    function handleCancelClick(e) {
      const btn = e.target.closest('[data-cancel-id]');
      if (!btn) return;
      pendingCancelId = Number(btn.dataset.cancelId);
      openModal(confirmOverlay);
    }
    tableBody.addEventListener('click', handleCancelClick);
    cardList.addEventListener('click', handleCancelClick);
  
    /* ---------------- کنترل مودال‌ها ---------------- */
    function openModal(overlay) {
      overlay.hidden = false;
      document.body.style.overflow = 'hidden';
    }
    function closeModal(overlay) {
      overlay.hidden = true;
      if (confirmOverlay.hidden && successOverlay.hidden) {
        document.body.style.overflow = '';
      }
    }
  
    [confirmOverlay, successOverlay].forEach((overlay) => {
      overlay.addEventListener('click', (e) => {
        if (e.target === overlay) closeModal(overlay);
      });
    });
    document.addEventListener('keydown', (e) => {
      if (e.key !== 'Escape') return;
      if (!confirmOverlay.hidden) closeModal(confirmOverlay);
      if (!successOverlay.hidden) closeModal(successOverlay);
    });
  
    confirmCloseBtn.addEventListener('click', () => closeModal(confirmOverlay));
    confirmCancelBtn.addEventListener('click', () => closeModal(confirmOverlay));
  
    successCloseBtn.addEventListener('click', () => closeModal(successOverlay));
    successOkBtn.addEventListener('click', () => closeModal(successOverlay));
  
    /* ---------------- تایید نهایی لغو رزرو ---------------- */
    confirmOkBtn.addEventListener('click', async () => {
      if (pendingCancelId == null) return;
  
      confirmOkBtn.disabled = true;
      confirmOkBtn.textContent = 'در حال لغو...';
  
      try {
        await cancelReservationRequest(pendingCancelId);
  
        // آپدیت وضعیت محلی پس از موفقیت سرور
        const item = reservations.find((r) => r.id === pendingCancelId);
        if (item) item.status = 'cancel-user';
  
        renderAll();
        closeModal(confirmOverlay);
        openModal(successOverlay);
      } catch (err) {
        // در صورت خطا می‌توانید یک پیام خطا/toast اختصاصی خودتان را نشان دهید
        alert('لغو رزرو با خطا مواجه شد. لطفاً دوباره تلاش کنید.');
        console.error(err);
      } finally {
        confirmOkBtn.disabled = false;
        confirmOkBtn.textContent = 'لغو رزرو';
        pendingCancelId = null;
      }
    });
  
    /* ---------------- اتصال به بک‌اند ----------------
       این تابع را با فراخوانی واقعی API خودتان جایگزین کنید، مثال:
  
       function cancelReservationRequest(id) {
         return fetch(`/api/reservations/${id}/cancel`, { method: 'POST' })
           .then((res) => { if (!res.ok) throw new Error('cancel failed'); });
       }
    --------------------------------------------------- */
    function cancelReservationRequest(id) {
      return new Promise((resolve) => setTimeout(resolve, 600));
    }
  
    /* ---------------- API عمومی برای تزریق دیتای واقعی ---------------- */
    window.loadReservations = function (data) {
      reservations = Array.isArray(data) ? data : [];
      renderAll();
    };
  
    /* ---------------- شروع اولیه ---------------- */
    loadReservations(MOCK_RESERVATIONS);
  
  })();
  

