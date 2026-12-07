/* ==========================================================================
   Heritage Motors — Main Front-End Script
   Vanilla JS only; runs progressively on all pages via <script defer>.
   ========================================================================== */

(function () {
  'use strict';

  // Reveal JavaScript-only controls only after this file runs.
  document.documentElement.classList.remove('no-js');
  document.documentElement.classList.add('js');

  /* ------------------------------------------------------------------------
     1. Car Card Galleries: hover/focus slideshow, buttons, dots, pause
     ------------------------------------------------------------------------ */
  function initGalleries() {
    var cards = document.querySelectorAll('[data-car-card]');
    if (!cards.length) return;

    var reduceMotion = window.matchMedia &&
      window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    cards.forEach(function (card) {
      var slides = Array.prototype.slice.call(card.querySelectorAll('.slide'));
      if (slides.length < 2) return;

      var prevBtn = card.querySelector('[data-gallery-prev]');
      var nextBtn = card.querySelector('[data-gallery-next]');
      var pauseBtn = card.querySelector('[data-gallery-pause]');
      var dots = Array.prototype.slice.call(card.querySelectorAll('[data-gallery-dot]'));
      var pauseText = pauseBtn ? pauseBtn.querySelector('.gallery-pause__text') : null;
      var cardTitleEl = card.querySelector('.car-card__link');
      var cardTitle = cardTitleEl ? cardTitleEl.textContent.trim() : '';

      var index = 0;
      var auto = !reduceMotion;
      var timer = null;
      var hovering = false;
      var focused = false;

      function render() {
        slides.forEach(function (slide, i) {
          var active = i === index;
          slide.classList.toggle('is-active', active);
          slide.setAttribute('aria-hidden', active ? 'false' : 'true');
          var img = slide.querySelector('img');
          if (img) {
            if (active) {
              img.removeAttribute('aria-hidden');
              var labelEl = slide.querySelector('.slide__label');
              var labelText = labelEl ? labelEl.textContent.trim() : '';
              if (cardTitle && !img.alt) {
                img.alt = cardTitle + (labelText ? ', ' + labelText : '');
              }
            } else {
              img.setAttribute('aria-hidden', 'true');
            }
          }
        });
        dots.forEach(function (dot, i) {
          if (i === index) {
            dot.setAttribute('aria-current', 'true');
          } else {
            dot.removeAttribute('aria-current');
          }
        });
        if (pauseBtn) {
          pauseBtn.classList.toggle('is-paused', !auto);
          pauseBtn.setAttribute('aria-label', auto ? 'Pause slideshow' : 'Play slideshow');
          if (pauseText) pauseText.textContent = auto ? 'Pause' : 'Play';
        }
      }

      function advance(step) {
        index = (index + step + slides.length) % slides.length;
        render();
      }

      function stopTimer() {
        if (timer) {
          clearInterval(timer);
          timer = null;
        }
      }

      function startTimer() {
        if (timer || !auto) return;
        timer = setInterval(function () {
          advance(1);
        }, 1000);
      }

      function setAuto(value) {
        auto = value;
        stopTimer();
        if (auto) startTimer();
        render();
      }

      function resetWhenIdle() {
        if (!hovering && !focused) {
          stopTimer();
          if (auto) {
            index = 0;
            render();
          }
        }
      }

      card.addEventListener('mouseenter', function () {
        hovering = true;
        startTimer();
      });
      card.addEventListener('mouseleave', function () {
        hovering = false;
        resetWhenIdle();
      });
      card.addEventListener('focusin', function () {
        focused = true;
        startTimer();
      });
      card.addEventListener('focusout', function (event) {
        if (!card.contains(event.relatedTarget)) {
          focused = false;
          resetWhenIdle();
        }
      });

      if (prevBtn) {
        prevBtn.addEventListener('click', function () {
          setAuto(false);
          advance(-1);
        });
      }
      if (nextBtn) {
        nextBtn.addEventListener('click', function () {
          setAuto(false);
          advance(1);
        });
      }
      dots.forEach(function (dot, i) {
        dot.addEventListener('click', function () {
          setAuto(false);
          index = i;
          render();
        });
      });
      if (pauseBtn) {
        pauseBtn.addEventListener('click', function () {
          setAuto(!auto);
        });
      }

      render();
    });
  }

  /* ------------------------------------------------------------------------
     2. Bottom Navigation Active State (from URL)
     ------------------------------------------------------------------------ */
  function initBottomNav() {
    var navLinks = document.querySelectorAll('.bnav__link');
    if (!navLinks.length) return;

    // Extract current page filename; treat directory root as index.html
    var path = window.location.pathname;
    var currentFile = path.substring(path.lastIndexOf('/') + 1) || 'index.html';

    // Map checkout flow back to the Buy destination in the 5-item bar
    var activeHref = currentFile === 'payment.html' ? 'buy.html' : currentFile;

    navLinks.forEach(function (link) {
      var href = link.getAttribute('href');
      if (href === activeHref) {
        link.setAttribute('aria-current', 'page');
      } else {
        link.removeAttribute('aria-current');
      }
    });
  }

  /* ------------------------------------------------------------------------
     3. Explore Page: Decade Links & Search Filtering
     ------------------------------------------------------------------------ */
  function initExploreFilters() {
    var grid = document.getElementById('catalogue-grid');
    if (!grid) return;

    var chips = document.querySelectorAll('.era-chip');
    var cards = grid.querySelectorAll('.car-card');
    var searchInput = document.getElementById('search-cars');
    var marqueSelect = document.getElementById('filter-marque');
    var searchForm = document.getElementById('explore-search-form');
    var countEl = document.getElementById('explore-count');
    var resetBtn = document.getElementById('explore-reset');
    var emptyEl = document.getElementById('explore-empty');
    var emptyResetBtn = document.getElementById('explore-empty-reset');

    var activeEra = 'all';
    var activeMarque = 'all';

    function currentQuery() {
      return searchInput ? searchInput.value.trim() : '';
    }

    function currentMarque() {
      return marqueSelect ? marqueSelect.value : activeMarque;
    }

    function buildUrl() {
      var params = new URLSearchParams();
      if (activeEra !== 'all') params.set('era', activeEra);
      if (currentMarque() !== 'all') params.set('marque', currentMarque());
      if (currentQuery()) params.set('q', currentQuery());
      var qs = params.toString();
      return 'explore.html' + (qs ? '?' + qs : '');
    }

    function writeUrl(mode) {
      var method = mode === 'push' ? 'pushState' : 'replaceState';
      if (!window.history || !window.history[method]) return;
      window.history[method](null, '', buildUrl());
    }

    function applyFilters() {
      var query = currentQuery().toLowerCase();
      var marque = currentMarque();
      var visibleCount = 0;

      cards.forEach(function (card) {
        var cardEra = card.getAttribute('data-era');
        var matchesEra = activeEra === 'all' || cardEra === activeEra;
        var cardMarque = card.getAttribute('data-marque') || '';
        var matchesMarque = marque === 'all' || cardMarque === marque;
        var searchText = (card.getAttribute('data-search') || card.textContent || '').toLowerCase();
        var matchesQuery = !query || searchText.indexOf(query) !== -1;
        var shouldShow = matchesEra && matchesMarque && matchesQuery;

        card.classList.toggle('hidden', !shouldShow);
        if (shouldShow) visibleCount += 1;
      });

      if (countEl) {
        countEl.textContent = 'Showing ' + visibleCount + ' of ' + cards.length + ' vehicles';
      }
      if (emptyEl) {
        emptyEl.classList.toggle('hidden', visibleCount > 0);
      }
      if (resetBtn) {
        resetBtn.classList.toggle('hidden', activeEra === 'all' && marque === 'all' && !query);
      }
    }

    function setActiveEra(era) {
      activeEra = era;
      chips.forEach(function (chip) {
        var isActive = chip.getAttribute('data-era-filter') === era;
        chip.classList.toggle('is-active', isActive);
        if (isActive) {
          chip.setAttribute('aria-current', 'true');
        } else {
          chip.removeAttribute('aria-current');
        }
      });
      applyFilters();
    }

    function resetFilters() {
      if (searchInput) searchInput.value = '';
      if (marqueSelect) marqueSelect.value = 'all';
      activeMarque = 'all';
      setActiveEra('all');
      writeUrl('replace');
      if (searchInput) searchInput.focus();
    }

    // Keep the visual state in sync with ?era=, ?marque=, and ?q=, including after Back/Forward.
    function readUrl() {
      var params = new URLSearchParams(window.location.search);
      var era = params.get('era');
      var marque = params.get('marque') || 'all';
      var query = params.get('q') || '';
      if (searchInput) searchInput.value = query;
      if (marqueSelect) {
        var hasMarque = false;
        Array.prototype.forEach.call(marqueSelect.options, function (opt) {
          if (opt.value === marque) hasMarque = true;
        });
        marqueSelect.value = hasMarque ? marque : 'all';
      }
      activeMarque = marqueSelect ? marqueSelect.value : 'all';
      var validEra = false;
      chips.forEach(function (chip) {
        if (chip.getAttribute('data-era-filter') === era) validEra = true;
      });
      setActiveEra(validEra ? era : 'all');
    }

    chips.forEach(function (chip) {
      chip.addEventListener('click', function (event) {
        if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        setActiveEra(chip.getAttribute('data-era-filter'));
        writeUrl('push');
      });
    });

    if (marqueSelect) {
      marqueSelect.addEventListener('change', function () {
        activeMarque = marqueSelect.value;
        applyFilters();
        writeUrl('push');
      });
    }

    if (searchInput) {
      searchInput.addEventListener('input', function () {
        applyFilters();
        writeUrl('replace');
      });
    }
    if (searchForm) {
      searchForm.addEventListener('submit', function (event) {
        event.preventDefault();
        applyFilters();
        writeUrl('push');
      });
    }
    if (resetBtn) resetBtn.addEventListener('click', resetFilters);
    if (emptyResetBtn) emptyResetBtn.addEventListener('click', resetFilters);

    window.addEventListener('popstate', readUrl);

    readUrl();
  }

  /* ------------------------------------------------------------------------
     3b. Buy Page: Marque Quick-Filter Chips
     ------------------------------------------------------------------------ */
  function initBuyFilters() {
    var list = document.getElementById('buy-dossier-list');
    if (!list) return;

    var chips = document.querySelectorAll('[data-buy-marque]');
    var dossiers = list.querySelectorAll('.detail');
    var countEl = document.getElementById('buy-count');
    var resetBtn = document.getElementById('buy-reset');
    var activeMarque = 'all';

    function buildUrl() {
      var params = new URLSearchParams();
      if (activeMarque !== 'all') params.set('marque', activeMarque);
      var qs = params.toString();
      return 'buy.html' + (qs ? '?' + qs : '');
    }

    function writeUrl(mode) {
      var method = mode === 'push' ? 'pushState' : 'replaceState';
      if (!window.history || !window.history[method]) return;
      window.history[method](null, '', buildUrl());
    }

    function applyMarque(marque) {
      activeMarque = marque;
      var visible = 0;

      dossiers.forEach(function (item) {
        var id = item.id || '';
        var matches = marque === 'all' || id.indexOf(marque + '-') === 0;
        item.classList.toggle('hidden', !matches);
        if (matches) visible += 1;
      });

      chips.forEach(function (chip) {
        var isActive = chip.getAttribute('data-buy-marque') === marque;
        chip.classList.toggle('is-active', isActive);
        if (isActive) chip.setAttribute('aria-current', 'true');
        else chip.removeAttribute('aria-current');
      });

      if (countEl) {
        countEl.textContent = 'Showing ' + visible + ' of ' + dossiers.length + ' dossiers';
      }
      if (resetBtn) {
        resetBtn.classList.toggle('hidden', marque === 'all');
      }
    }

    function readUrl() {
      var params = new URLSearchParams(window.location.search);
      var marque = params.get('marque') || 'all';
      var valid = false;
      chips.forEach(function (chip) {
        if (chip.getAttribute('data-buy-marque') === marque) valid = true;
      });
      applyMarque(valid ? marque : 'all');
    }

    chips.forEach(function (chip) {
      chip.addEventListener('click', function (event) {
        if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        applyMarque(chip.getAttribute('data-buy-marque'));
        writeUrl('push');
      });
    });

    if (resetBtn) {
      resetBtn.addEventListener('click', function () {
        applyMarque('all');
        writeUrl('replace');
      });
    }

    window.addEventListener('popstate', readUrl);
    readUrl();
  }

  /* ------------------------------------------------------------------------
     4. Payment Page: ?car= Lookup & Reservation Form Validation
     ------------------------------------------------------------------------ */
  function initPaymentPage() {
    var form = document.getElementById('checkout-form');
    if (!form) return;

    var TRANSPORT_FEE = 2400;
    var DEFAULT_CAR_KEY = 'mercedes-300sl-gullwing';
    var CARS = {
      "porsche-356-speedster": { name: "1955 Porsche 356 Speedster", price: 395000 },
      "porsche-356-carrera": { name: "1956 Porsche 356 Carrera", price: 685000 },
      "porsche-550-spyder": { name: "1955 Porsche 550 Spyder", price: 4500000 },
      "porsche-911-1964": { name: "1964 Porsche 911", price: 275000 },
      "porsche-911-carrera-rs-27": { name: "1973 Porsche 911 Carrera RS 2.7", price: 540000 },
      "ferrari-166-mm-barchetta": { name: "1949 Ferrari 166 MM Barchetta", price: 5500000 },
      "ferrari-250-gt-lusso": { name: "1963 Ferrari 250 GT Berlinetta Lusso", price: 1800000 },
      "ferrari-250-gt-california-spyder": { name: "1961 Ferrari 250 GT California Spyder", price: 15000000 },
      "ferrari-250-testa-rossa": { name: "1958 Ferrari 250 Testa Rossa", price: 12000000 },
      "ferrari-250-gto": { name: "1962 Ferrari 250 GTO", price: 45000000 },
      "mercedes-540k-special-roadster": { name: "1937 Mercedes-Benz 540K Special Roadster", price: 8000000 },
      "mercedes-300sl-gullwing": { name: "1955 Mercedes-Benz 300 SL Gullwing", price: 1420000 },
      "mercedes-190sl": { name: "1957 Mercedes-Benz 190 SL", price: 185000 },
      "mercedes-300sl-roadster": { name: "1958 Mercedes-Benz 300 SL Roadster", price: 1250000 },
      "mercedes-280sl-pagoda": { name: "1969 Mercedes-Benz 280 SL Pagoda", price: 145000 },
      "jaguar-xk120": { name: "1951 Jaguar XK120", price: 135000 },
      "jaguar-c-type": { name: "1952 Jaguar C-Type", price: 5000000 },
      "jaguar-d-type": { name: "1955 Jaguar D-Type", price: 6000000 },
      "jaguar-e-type-series-1": { name: "1961 Jaguar E-Type Series 1", price: 165000 },
      "jaguar-xj6-series-1": { name: "1969 Jaguar XJ6 Series 1", price: 32000 },
      "rolls-royce-silver-ghost": { name: "1912 Rolls-Royce Silver Ghost", price: 950000 },
      "rolls-royce-phantom-i": { name: "1928 Rolls-Royce Phantom I", price: 450000 },
      "rolls-royce-phantom-ii": { name: "1933 Rolls-Royce Phantom II", price: 325000 },
      "rolls-royce-silver-cloud": { name: "1957 Rolls-Royce Silver Cloud", price: 85000 },
      "rolls-royce-silver-shadow": { name: "1967 Rolls-Royce Silver Shadow", price: 38000 }
    };

    var params = new URLSearchParams(window.location.search);
    var carKey = params.get('car');
    var selectedCar = CARS[carKey];
    var selectedKey = carKey;

    var nameEl = document.getElementById('summary-car-name');
    var priceEl = document.getElementById('summary-car-price');
    var totalEl = document.getElementById('summary-total');
    var imgEl = document.getElementById('summary-car-img');
    var selectEl = document.getElementById('summary-car-select');
    var submitLabelEl = document.getElementById('submit-label');
    var fallbackNoteEl = document.getElementById('summary-fallback-note');

    if (!selectedCar) {
      selectedCar = CARS[DEFAULT_CAR_KEY];
      selectedKey = DEFAULT_CAR_KEY;
      if (carKey && fallbackNoteEl) {
        fallbackNoteEl.textContent = 'Unrecognized vehicle "' + carKey + '". Showing ' + selectedCar.name + '.';
        fallbackNoteEl.classList.remove('hidden');
      }
    }

    var total = 0;
    var formattedPrice = '';
    var formattedTotal = '';

    function applySelectedCar(key, updateUrl) {
      selectedKey = CARS[key] ? key : DEFAULT_CAR_KEY;
      selectedCar = CARS[selectedKey];
      total = selectedCar.price + TRANSPORT_FEE;
      formattedPrice = '$' + selectedCar.price.toLocaleString('en-US');
      formattedTotal = '$' + total.toLocaleString('en-US');

      if (nameEl) nameEl.textContent = selectedCar.name;
      if (priceEl) priceEl.textContent = formattedPrice;
      if (totalEl) totalEl.textContent = formattedTotal;
      if (imgEl) {
        imgEl.src = 'photos/' + selectedKey + '-1.jpg';
        imgEl.alt = selectedCar.name + ' exterior view';
      }
      if (selectEl && selectEl.value !== selectedKey) {
        selectEl.value = selectedKey;
      }
      if (updateUrl && window.history && window.history.replaceState) {
        window.history.replaceState(null, '', 'payment.html?car=' + encodeURIComponent(selectedKey));
      }
    }

    if (selectEl) {
      Object.keys(CARS).forEach(function (key) {
        var opt = document.createElement('option');
        opt.value = key;
        opt.textContent = CARS[key].name;
        selectEl.appendChild(opt);
      });
      selectEl.addEventListener('change', function () {
        if (fallbackNoteEl) fallbackNoteEl.classList.add('hidden');
        resetCompletedState();
        applySelectedCar(selectEl.value, true);
      });
    }

    applySelectedCar(selectedKey, false);
    if (submitLabelEl) submitLabelEl.textContent = 'Check details';

    // Form validation runs in the browser; no reservation or payment is submitted.
    form.noValidate = true;

    var feedbackEl = document.getElementById('form-feedback');
    var confirmedEl = document.getElementById('confirmed');
    var confirmedTextEl = document.getElementById('confirmed-text');

    var submitBtn = form.querySelector('button[type="submit"]');
    var submitText = submitLabelEl ? submitLabelEl.textContent : 'Check details';
    var touched = {};
    var completed = false;

    function digitsOnly(value) {
      return (value || '').replace(/[^0-9]/g, '');
    }

    function getFieldError(field) {
      return document.getElementById(field.id + '-error');
    }

    function showFieldError(field, message) {
      var errorEl = getFieldError(field);
      if (errorEl) {
        errorEl.textContent = message;
        errorEl.hidden = false;
      }
      field.classList.add('input--invalid');
      field.setAttribute('aria-invalid', 'true');
    }

    function clearFieldError(field) {
      var errorEl = getFieldError(field);
      if (errorEl) {
        errorEl.textContent = '';
        errorEl.hidden = true;
      }
      field.classList.remove('input--invalid');
      field.removeAttribute('aria-invalid');
    }

    function fieldHasError(field) {
      return field.classList.contains('input--invalid');
    }

    /* --- Field rules: each returns '' when valid, or a short reason. --- */

    function validateName(field) {
      var value = field.value.trim();
      if (!value) return 'Enter your full name.';
      if (value.length < 2) return 'Your name is too short.';
      if (value.length > 60) return 'Keep your name under 60 characters.';
      if (/[0-9]/.test(value)) return 'Names cannot contain numbers.';
      if (!/^[\p{L}\p{M}\s.'’-]+$/u.test(value)) {
        return 'Use letters, spaces, hyphens or apostrophes only.';
      }
      if (value.split(/\s+/).length < 2) {
        return 'Include both your first and last name.';
      }
      return '';
    }

    function validateEmail(field) {
      var value = field.value.trim();
      if (!value) return 'Enter your email address.';
      if (value.length > 254) return 'This email address is too long.';
      if (!/^[^\s@]+@[^\s@]+\.[A-Za-z]{2,}$/.test(value)) {
        return 'Enter a valid email address, like name@example.com.';
      }
      return '';
    }

    function validatePhone(field) {
      var value = field.value.trim();
      if (!value) return 'Enter your telephone number.';
      if (!/^\+?[0-9\s().-]+$/.test(value)) return 'Use digits and phone symbols only.';
      if (value.indexOf('+') > 0) return 'The + symbol must come first.';
      var count = digitsOnly(value).length;
      if (count < 7 || count > 15) return 'Enter 7 to 15 digits for the phone number.';
      return '';
    }

    function validateStreet(field) {
      var value = field.value.trim();
      if (!value) return 'Enter your street address.';
      if (value.length < 4) return 'Street address is too short.';
      if (value.length > 100) return 'Keep the street address under 100 characters.';
      if (!/[\p{L}]/u.test(value)) return 'Enter a valid street address.';
      return '';
    }

    function validateCity(field) {
      var value = field.value.trim();
      if (!value) return 'Enter your city.';
      if (value.length < 2) return 'City name is too short.';
      if (!/^[\p{L}\p{M}\s.'’-]+$/u.test(value)) return 'Use letters only for the city.';
      return '';
    }

    function validatePostal(field) {
      var value = field.value.trim();
      if (!value) return 'Enter your postal code.';
      if (!/^[A-Za-z0-9][A-Za-z0-9 -]{1,8}[A-Za-z0-9]$/.test(value)) {
        return 'Enter a valid postal code (3 to 10 letters or digits).';
      }
      if (!/[0-9]/.test(value)) return 'Postal code must include at least one digit.';
      return '';
    }

    function cardBrand(digits) {
      if (/^4/.test(digits)) return 'Visa';
      if (/^(5[1-5]|2[2-7])/.test(digits)) return 'Mastercard';
      if (/^3[47]/.test(digits)) return 'American Express';
      if (/^(6011|65|64[4-9])/.test(digits)) return 'Discover';
      return '';
    }

    function luhnValid(digits) {
      var sum = 0;
      var double = false;
      for (var i = digits.length - 1; i >= 0; i -= 1) {
        var digit = parseInt(digits.charAt(i), 10);
        if (double) {
          digit *= 2;
          if (digit > 9) digit -= 9;
        }
        sum += digit;
        double = !double;
      }
      return sum % 10 === 0;
    }

    function validateCard(field) {
      var digits = digitsOnly(field.value);
      if (!digits) return 'Enter your card number.';
      if (digits.length < 13 || digits.length > 19) {
        return 'Card number must have 13 to 19 digits.';
      }
      if (!luhnValid(digits)) return 'This card number does not look valid. Check the digits.';
      return '';
    }

    function validateExpiry(field) {
      var value = field.value.trim();
      if (!value) return 'Enter the card expiry date.';
      var match = /^([0-9]{2})\/([0-9]{2})$/.exec(value);
      if (!match) return 'Use MM/YY, for example 08/29.';
      var month = parseInt(match[1], 10);
      var year = 2000 + parseInt(match[2], 10);
      var now = new Date();
      var thisYear = now.getFullYear();
      var thisMonth = now.getMonth() + 1;
      if (month < 1 || month > 12) return 'Month must be between 01 and 12.';
      if (year < thisYear || (year === thisYear && month < thisMonth)) {
        return 'This card has expired.';
      }
      if (year > thisYear + 20) return 'Check the expiry year.';
      return '';
    }

    function validateCvc(field) {
      var value = field.value.trim();
      if (!value) return 'Enter the security code.';
      if (!/^[0-9]+$/.test(value)) return 'Security code must be digits only.';
      var cardField = document.getElementById('card-number');
      var brand = cardField ? cardBrand(digitsOnly(cardField.value)) : '';
      if (brand === 'American Express') {
        return value.length === 4 ? '' : 'American Express codes have 4 digits.';
      }
      if (value.length !== 3) {
        return brand ? 'This card uses a 3-digit security code.' : 'Enter the 3-digit security code.';
      }
      return '';
    }

    var VALIDATORS = {
      'buyer-name': validateName,
      'buyer-email': validateEmail,
      'buyer-phone': validatePhone,
      'delivery-street': validateStreet,
      'delivery-city': validateCity,
      'delivery-postal': validatePostal,
      'card-number': validateCard,
      'card-expiry': validateExpiry,
      'card-cvc': validateCvc
    };

    function validateField(field) {
      var validator = VALIDATORS[field.id];
      if (validator) return validator(field);
      return field.value.trim() ? '' : 'This field is required.';
    }

    function checkField(field) {
      var message = validateField(field);
      if (message) {
        showFieldError(field, message);
        return false;
      }
      clearFieldError(field);
      return true;
    }

    /* --- Gentle clean-up and live formatting of the tricky fields. --- */

    function normalizeField(field) {
      if (field.id === 'buyer-name' || field.id === 'delivery-street' || field.id === 'delivery-city') {
        field.value = field.value.replace(/\s+/g, ' ').trim();
      } else if (field.id === 'buyer-email' || field.id === 'buyer-phone') {
        field.value = field.value.trim();
      } else if (field.id === 'delivery-postal') {
        field.value = field.value.trim().toUpperCase();
      }
    }

    function setCaretFromDigits(field, formatted, digitsBefore) {
      if (document.activeElement !== field) return;
      var position = 0;
      var seen = 0;
      while (position < formatted.length && seen < digitsBefore) {
        if (/[0-9]/.test(formatted.charAt(position))) seen += 1;
        position += 1;
      }
      field.setSelectionRange(position, position);
    }

    function formatCardNumber(field) {
      var raw = field.value;
      var caret = field.selectionStart == null ? raw.length : field.selectionStart;
      var digitsBefore = digitsOnly(raw.slice(0, caret)).length;
      var digits = digitsOnly(raw).slice(0, 19);
      var formatted = '';
      for (var i = 0; i < digits.length; i += 1) {
        if (i > 0 && i % 4 === 0) formatted += ' ';
        formatted += digits.charAt(i);
      }
      if (formatted === raw) return;
      field.value = formatted;
      setCaretFromDigits(field, formatted, digitsBefore);
    }

    function formatExpiry(field) {
      var raw = field.value;
      var caret = field.selectionStart == null ? raw.length : field.selectionStart;
      var digitsBefore = digitsOnly(raw.slice(0, caret)).length;
      var digits = digitsOnly(raw).slice(0, 4);
      var formatted = digits.length > 2 ? digits.slice(0, 2) + '/' + digits.slice(2) : digits;
      if (formatted === raw) return;
      field.value = formatted;
      setCaretFromDigits(field, formatted, digitsBefore);
    }

    function sanitizePhone(field) {
      var raw = field.value;
      var cleaned = raw.replace(/[^0-9+()\s.-]/g, '');
      cleaned = cleaned.indexOf('+') === 0
        ? '+' + cleaned.slice(1).replace(/\+/g, '')
        : cleaned.replace(/\+/g, '');
      if (cleaned === raw) return;
      var caret = field.selectionStart == null ? raw.length : field.selectionStart;
      var digitsBefore = digitsOnly(raw.slice(0, caret)).length;
      field.value = cleaned;
      setCaretFromDigits(field, cleaned, digitsBefore);
    }

    function sanitizeCvc(field) {
      var cleaned = digitsOnly(field.value).slice(0, 4);
      if (cleaned !== field.value) field.value = cleaned;
    }

    function sanitizePostal(field) {
      var cleaned = field.value.replace(/[^A-Za-z0-9 -]/g, '');
      if (cleaned !== field.value) field.value = cleaned;
    }

    function showFeedback(message, isError) {
      if (!feedbackEl) return;
      feedbackEl.textContent = message;
      feedbackEl.classList.remove('hidden', 'form-feedback--error', 'form-feedback--ok');
      feedbackEl.classList.add(isError ? 'form-feedback--error' : 'form-feedback--ok');
    }

    function hideFeedback() {
      if (!feedbackEl) return;
      feedbackEl.textContent = '';
      feedbackEl.classList.add('hidden');
      feedbackEl.classList.remove('form-feedback--error', 'form-feedback--ok');
    }

    function resetCompletedState() {
      if (!completed) return;
      completed = false;
      if (confirmedEl) confirmedEl.classList.add('hidden');
      hideFeedback();
      if (submitBtn) submitBtn.disabled = false;
      if (submitLabelEl) submitLabelEl.textContent = submitText;
    }

    form.addEventListener('input', function (event) {
      var field = event.target;
      if (!field || !VALIDATORS[field.id]) return;
      resetCompletedState();
      hideFeedback();

      if (field.id === 'buyer-phone') sanitizePhone(field);
      if (field.id === 'delivery-postal') sanitizePostal(field);
      if (field.id === 'card-number') formatCardNumber(field);
      if (field.id === 'card-expiry') formatExpiry(field);
      if (field.id === 'card-cvc') sanitizeCvc(field);

      // Update an existing error live; brand-new errors wait for blur or submit.
      if (fieldHasError(field)) {
        var message = validateField(field);
        if (message) showFieldError(field, message);
        else clearFieldError(field);
      }

      // A different card brand can change how many digits the security code needs.
      if (field.id === 'card-number') {
        var cvcField = document.getElementById('card-cvc');
        if (cvcField && touched[cvcField.id]) checkField(cvcField);
      }
    });

    form.addEventListener('focusout', function (event) {
      var field = event.target;
      if (!field || !VALIDATORS[field.id]) return;
      touched[field.id] = true;
      normalizeField(field);
      checkField(field);
    });

    form.addEventListener('submit', function (event) {
      event.preventDefault();

      var fields = form.querySelectorAll('input[required]');
      var firstInvalid = null;
      var invalidCount = 0;

      fields.forEach(function (field) {
        touched[field.id] = true;
        normalizeField(field);
        if (!checkField(field)) {
          invalidCount += 1;
          if (!firstInvalid) firstInvalid = field;
        }
      });

      if (firstInvalid) {
        resetCompletedState();
        showFeedback(
          'Please fix the ' + invalidCount + ' highlighted field' +
          (invalidCount === 1 ? '' : 's') +           ' before checking your details.',
          true
        );
        firstInvalid.focus();
        return;
      }

      // Valid entries are confirmed locally; nothing is transmitted or stored.
      var buyerName = document.getElementById('buyer-name').value.trim();
      var deliveryCity = document.getElementById('delivery-city').value.trim();
      var summaryMsg =
        'The details for ' + selectedCar.name + ' (' + formattedTotal + ') were checked locally for ' +
        buyerName + ', with delivery to ' + deliveryCity + '. No reservation was placed, no payment ' +
        'was processed, and no card details were sent or stored.';

      showFeedback(summaryMsg, false);
      if (confirmedEl && confirmedTextEl) {
        confirmedTextEl.textContent = summaryMsg;
        confirmedEl.classList.remove('hidden');
        completed = true;
        if (submitBtn) submitBtn.disabled = true;
        if (submitLabelEl) submitLabelEl.textContent = 'Details checked locally';
        confirmedEl.focus();
      }
    });
  }

  /* ------------------------------------------------------------------------
     Initialize on DOM ready
     ------------------------------------------------------------------------ */
  initGalleries();
  initBottomNav();
  initExploreFilters();
  initBuyFilters();
  initPaymentPage();
})();
