/* AI 智慧應用人才培訓班 — 前端互動（原生 JS，無任何外部相依）
   1. 手機選單開關
   2. 捲動時頁首陰影
   3. 進度條進場動畫
   4. 報名表單：前端驗證 + fetch 送出 + 伺服器錯誤對應
   ========================================================================== */
(function () {
  'use strict';

  /* ---------------------------- 1. 手機選單 ---------------------------- */
  var navToggle = document.querySelector('.nav-toggle');
  var primaryNav = document.getElementById('primary-nav');

  if (navToggle && primaryNav) {
    navToggle.addEventListener('click', function () {
      var isOpen = primaryNav.classList.toggle('is-open');
      navToggle.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
      navToggle.setAttribute('aria-label', isOpen ? '關閉選單' : '開啟選單');
    });

    primaryNav.addEventListener('click', function (event) {
      if (event.target.closest('a') && primaryNav.classList.contains('is-open')) {
        primaryNav.classList.remove('is-open');
        navToggle.setAttribute('aria-expanded', 'false');
      }
    });

    document.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && primaryNav.classList.contains('is-open')) {
        primaryNav.classList.remove('is-open');
        navToggle.setAttribute('aria-expanded', 'false');
        navToggle.focus();
      }
    });
  }

  /* ---------------------------- 2. 頁首陰影 ---------------------------- */
  var header = document.getElementById('siteHeader');
  if (header) {
    var onScroll = function () {
      header.classList.toggle('is-scrolled', window.scrollY > 8);
    };
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
  }

  /* ------------------------- 3. 進度條進場動畫 ------------------------- */
  var fills = document.querySelectorAll('.bar-fill, .stack-seg');
  if (fills.length && 'IntersectionObserver' in window) {
    var targets = [];
    fills.forEach(function (el) {
      var width = el.style.width;
      if (!width) return;
      el.style.width = '0%';
      el.dataset.targetWidth = width;
      targets.push(el);
    });
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        var el = entry.target;
        var delay = Number(el.dataset.delay || 0);
        window.setTimeout(function () {
          el.style.width = el.dataset.targetWidth;
        }, delay);
        observer.unobserve(el);
      });
    }, { threshold: 0.2 });
    targets.forEach(function (el, index) {
      el.dataset.delay = String((index % 6) * 70);
      observer.observe(el);
    });
  }

  /* ---------------------------- 4. 報名表單 ---------------------------- */
  var form = document.getElementById('enrollForm');
  if (!form) return;

  var submitBtn = document.getElementById('submitBtn');
  var alertBox = document.getElementById('formAlert');
  var noteField = document.getElementById('note');
  var noteCount = document.getElementById('noteCount');

  var fieldLabels = {
    name: '姓名',
    phone: '手機號碼',
    email: '電子郵件',
    background: '身分別',
    note: '備註'
  };

  if (noteField && noteCount) {
    var syncCount = function () { noteCount.textContent = String(noteField.value.length); };
    noteField.addEventListener('input', syncCount);
    syncCount();
  }

  function clearErrors() {
    form.querySelectorAll('.field').forEach(function (field) {
      field.classList.remove('has-error');
    });
    form.querySelectorAll('[data-error-for]').forEach(function (el) {
      el.textContent = '';
      el.hidden = true;
    });
    if (alertBox) { alertBox.hidden = true; alertBox.className = 'form-alert'; alertBox.textContent = ''; }
  }

  function showFieldError(fieldName, message) {
    var holder = form.querySelector('[data-error-for="' + fieldName + '"]');
    if (holder) {
      holder.textContent = message;
      holder.hidden = false;
      var input = document.getElementById(fieldName);
      if (input && input.closest('.field')) input.closest('.field').classList.add('has-error');
    }
  }

  function showAlert(kind, message) {
    if (!alertBox) return;
    alertBox.textContent = message;
    alertBox.className = 'form-alert ' + (kind === 'success' ? 'is-success' : 'is-error');
    alertBox.hidden = false;
    alertBox.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }

  /* 前端先驗一次，僅為了即時回饋；真正的驗證在伺服器。 */
  function validate(payload) {
    var errors = {};
    if (!payload.name || payload.name.trim().length < 2) {
      errors.name = '請填寫姓名（至少 2 個字）';
    }
    var phone = (payload.phone || '').replace(/[\s\-()]/g, '');
    if (!/^09\d{8}$/.test(phone)) {
      errors.phone = '手機格式不正確，請填 09 開頭的 10 碼號碼';
    }
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(payload.email || '')) {
      errors.email = '電子郵件格式不正確';
    }
    return errors;
  }

  form.addEventListener('submit', function (event) {
    event.preventDefault();
    clearErrors();

    var formData = new FormData(form);
    var payload = {};
    formData.forEach(function (value, key) { payload[key] = String(value); });

    var errors = validate(payload);
    if (Object.keys(errors).length) {
      Object.keys(errors).forEach(function (key) { showFieldError(key, errors[key]); });
      showAlert('error', '有欄位需要修正，請檢查標紅的欄位。');
      var firstInvalid = form.querySelector('.has-error input, .has-error select, .has-error textarea');
      if (firstInvalid) firstInvalid.focus();
      return;
    }

    if (submitBtn) { submitBtn.disabled = true; submitBtn.textContent = '送出中…'; }

    fetch(form.action, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
      body: JSON.stringify(payload)
    })
      .then(function (response) {
        return response.json().catch(function () { return {}; }).then(function (body) {
          return { status: response.status, body: body };
        });
      })
      .then(function (result) {
        var body = result.body || {};
        if (result.status === 201 && body.success) {
          var name = (body.data && body.data.name) || payload.name;
          showAlert('success', '報名成功，' + name + ' 你好：' + (body.message || '我們已收到你的資料。'));
          form.reset();
          if (noteCount) noteCount.textContent = '0';
          if (submitBtn) { submitBtn.textContent = '已送出'; }
          return;
        }

        if (body.errors) {
          Object.keys(body.errors).forEach(function (key) {
            if (fieldLabels[key] || document.getElementById(key)) showFieldError(key, body.errors[key]);
          });
        }
        showAlert('error', body.message || '送出失敗，請稍後再試或直接聯繫主辦單位。');
        if (submitBtn) { submitBtn.disabled = false; submitBtn.textContent = '送出報名'; }
      })
      .catch(function () {
        showAlert('error', '網路連線異常，請稍後再試，或直接聯繫主辦單位。');
        if (submitBtn) { submitBtn.disabled = false; submitBtn.textContent = '送出報名'; }
      });
  });
})();
