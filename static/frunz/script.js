// Глобальные UI-элементы
const burger = document.querySelector('.burger');
const nav = document.querySelector('.nav');
const accessibilityBtn = document.querySelector('[data-accessibility-toggle]');

if (burger && nav) {
  burger.addEventListener('click', () => {
    const opened = nav.classList.toggle('is-open');
    burger.setAttribute('aria-expanded', String(opened));
  });
}

// Переключатель версии для слабовидящих
function applyAccessibilityMode(enabled) {
  document.body.classList.toggle('accessible', enabled);
  if (accessibilityBtn) {
    const nextLabel = enabled ? 'Обычная версия' : 'Версия для слабовидящих';
    if (!accessibilityBtn.classList.contains('access-icon-btn')) {
      accessibilityBtn.textContent = nextLabel;
    }
    accessibilityBtn.setAttribute('aria-label', nextLabel);
    accessibilityBtn.setAttribute('title', nextLabel);
    accessibilityBtn.setAttribute('aria-pressed', String(enabled));
  }
}

const storedAccessibility = localStorage.getItem('accessibilityMode') === '1';
applyAccessibilityMode(storedAccessibility);

if (accessibilityBtn) {
  accessibilityBtn.addEventListener('click', () => {
    const next = !document.body.classList.contains('accessible');
    localStorage.setItem('accessibilityMode', next ? '1' : '0');
    applyAccessibilityMode(next);
  });
}

// Фильтры для страниц мероприятий/клубов/новостей/документов
function initFilterableList() {
  const listRoot = document.querySelector('[data-list-root]');
  if (!listRoot) return;

  const items = [...listRoot.querySelectorAll('[data-item]')];
  const controls = [...document.querySelectorAll('[data-filter-control]')];
  const search = document.querySelector('[data-search-control]');

  function normalize(value) {
    return String(value || '').toLowerCase().trim();
  }

  function applyFilters() {
    const controlValues = {};
    controls.forEach((control) => {
      controlValues[control.dataset.filterControl] = normalize(control.value);
    });
    const query = normalize(search?.value);

    let visible = 0;
    items.forEach((item) => {
      const matchesControls = Object.entries(controlValues).every(([key, value]) => {
        if (!value || value === 'all') return true;
        return normalize(item.dataset[key]).includes(value);
      });
      const haystack = normalize(item.dataset.search || item.textContent);
      const matchesSearch = !query || haystack.includes(query);
      const show = matchesControls && matchesSearch;
      item.classList.toggle('hidden', !show);
      if (show) visible += 1;
    });

    const empty = document.querySelector('[data-empty-state]');
    if (empty) empty.classList.toggle('hidden', visible > 0);
  }

  controls.forEach((control) => control.addEventListener('change', applyFilters));
  if (search) search.addEventListener('input', applyFilters);
  applyFilters();
}

initFilterableList();

// Фильтр блока "Студии и направления". Карточки студий уже рендерятся Django из базы.
function initStudiosFilter() {
  const root = document.querySelector('[data-studio-filter]');
  if (!root) return;

  const direction = root.querySelector('[data-studio-direction]');
  const cost = root.querySelector('[data-studio-cost]');
  const ageInput = root.querySelector('[data-studio-age]');
  const applyBtn = root.querySelector('[data-studio-apply]');
  const groupsRoot = document.querySelector('[data-studio-groups]');
  const countNode = document.querySelector('[data-studios-count]');
  const emptyState = document.querySelector('[data-studio-empty]');
  const modal = document.querySelector('[data-studio-modal]');

  if (!direction || !cost || !ageInput || !applyBtn || !groupsRoot || !modal) return;

  const studioItems = [...groupsRoot.querySelectorAll('[data-studio-item]')];
  const studioGroups = [...groupsRoot.querySelectorAll('[data-studio-group]')];

  function toNumber(value, fallback) {
    const parsed = Number(value);
    return Number.isFinite(parsed) ? parsed : fallback;
  }

  function matchesAge(card, rawAge) {
    if (!rawAge) return true;
    const age = Number(rawAge);
    if (!Number.isFinite(age)) return true;
    const min = toNumber(card.dataset.ageMin, 0);
    const max = toNumber(card.dataset.ageMax, 99);
    return age >= min && age <= max;
  }

  function studioWord(count) {
    const mod10 = count % 10;
    const mod100 = count % 100;
    if (mod10 === 1 && mod100 !== 11) return 'студия';
    if ([2, 3, 4].includes(mod10) && ![12, 13, 14].includes(mod100)) return 'студии';
    return 'студий';
  }

  function setText(selector, value) {
    const node = modal.querySelector(selector);
    if (node) node.textContent = value || '';
  }

  function openModal(card) {
    const data = card.dataset;
    modal.classList.remove('hidden');
    modal.setAttribute('aria-hidden', 'false');

    setText('[data-modal-direction]', `${(data.directionTitle || 'Без направления').toUpperCase()} НАПРАВЛЕНИЕ`);
    setText('[data-modal-title]', data.title);
    setText('[data-modal-description]', data.description);
    setText('[data-modal-direction-tag]', data.directionTitle || 'Без направления');
    setText('[data-modal-age]', `Возраст: ${data.ageLabel || 'уточняется'}`);
    setText('[data-modal-cost]', `Стоимость: ${data.costLabel || card.querySelector('.studio-card-tags span:nth-child(2)')?.textContent?.replace('Стоимость: ', '') || 'уточняется'}`);
    setText('[data-modal-about]', data.about || data.description);
    setText('[data-modal-program]', data.program || data.schedule || 'Расписание уточняется');
    setText('[data-modal-audience]', data.location || 'Площадка уточняется');
    setText('[data-modal-important]', data.important || 'Перед записью уточните расписание, наличие мест и требования у администратора центра.');

    const mapLink = modal.querySelector('[data-modal-map]');
    if (mapLink) {
      if (data.mapUrl) {
        mapLink.href = data.mapUrl;
        mapLink.classList.remove('hidden');
      } else {
        mapLink.removeAttribute('href');
        mapLink.classList.add('hidden');
      }
    }

    const detailLink = modal.querySelector('[data-modal-detail]');
    if (detailLink) detailLink.href = data.detailUrl || '#';
  }

  function closeModal() {
    modal.classList.add('hidden');
    modal.setAttribute('aria-hidden', 'true');
  }

  modal.querySelectorAll('[data-studio-modal-close]').forEach((btn) => btn.addEventListener('click', closeModal));
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && !modal.classList.contains('hidden')) closeModal();
  });

  function applyStudiosFilter() {
    const selectedDirection = direction.value;
    const selectedCost = cost.value;
    const ageValue = ageInput.value;
    let visible = 0;

    studioItems.forEach((card) => {
      const directionOk = selectedDirection === 'all' || card.dataset.direction === selectedDirection;
      const costOk = selectedCost === 'all' || card.dataset.cost === selectedCost;
      const ageOk = matchesAge(card, ageValue);
      const show = directionOk && costOk && ageOk;
      card.classList.toggle('hidden', !show);
      if (show) visible += 1;
    });

    studioGroups.forEach((group) => {
      const visibleCards = [...group.querySelectorAll('[data-studio-item]:not(.hidden)')];
      group.classList.toggle('hidden', visibleCards.length === 0);
      const count = group.querySelector('[data-studio-group-count]');
      if (count) count.textContent = String(visibleCards.length);
    });

    if (countNode) countNode.textContent = `Показано ${visible} ${studioWord(visible)}.`;
    if (emptyState) {
      if (studioItems.length === 0) {
        emptyState.textContent = 'Студии пока не добавлены. Добавьте в админке «Направление студий», затем «Студию» — она появится здесь.';
        emptyState.classList.remove('hidden');
      } else {
        emptyState.textContent = 'Студии по заданным фильтрам не найдены.';
        emptyState.classList.toggle('hidden', visible > 0);
      }
    }
  }

  studioItems.forEach((card) => {
    const handler = () => openModal(card);
    card.addEventListener('click', (event) => {
      if (event.target.closest('a, button')) return;
      handler();
    });
    card.addEventListener('keydown', (event) => {
      if (event.key === 'Enter' || event.key === ' ') {
        event.preventDefault();
        handler();
      }
    });
  });

  applyBtn.addEventListener('click', applyStudiosFilter);
  direction.addEventListener('change', applyStudiosFilter);
  cost.addEventListener('change', applyStudiosFilter);
  ageInput.addEventListener('input', applyStudiosFilter);
  ageInput.addEventListener('keydown', (event) => {
    if (event.key === 'Enter') applyStudiosFilter();
  });

  applyStudiosFilter();
}

initStudiosFilter();

// Кликабельные карточки клубов с переходом в Яндекс Карты без поломки ссылок "Подробнее"
function initClubMapCards() {
  const cards = [...document.querySelectorAll('[data-map-url]')].filter((card) => card.dataset.mapUrl);
  if (!cards.length) return;

  cards.forEach((card) => {
    const url = card.dataset.mapUrl;
    const address = card.querySelector('.meta')?.textContent?.trim() || 'площадка';

    card.classList.add('club-map-card');
    card.setAttribute('tabindex', '0');
    card.setAttribute('aria-label', `Открыть на карте: ${address}`);

    const openMap = () => window.open(url, '_blank', 'noopener');
    card.addEventListener('click', (event) => {
      if (event.target.closest('a, button, input, select, textarea')) return;
      openMap();
    });
    card.addEventListener('keydown', (event) => {
      if ((event.key === 'Enter' || event.key === ' ') && !event.target.closest('a, button, input, select, textarea')) {
        event.preventDefault();
        openMap();
      }
    });
  });
}

initClubMapCards();

// Интерактивный календарь на главной
function initEventCalendar() {
  const calendars = [...document.querySelectorAll('[data-event-calendar]')];
  if (!calendars.length) return;

  const monthNames = [
    'Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь',
    'Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь'
  ];

  const normalizeDate = (date) => {
    const copy = new Date(date);
    copy.setHours(0, 0, 0, 0);
    return copy;
  };

  const toDateKey = (date) => {
    const y = date.getFullYear();
    const m = String(date.getMonth() + 1).padStart(2, '0');
    const d = String(date.getDate()).padStart(2, '0');
    return `${y}-${m}-${d}`;
  };

  const fromDateKey = (key) => {
    const [year, month, day] = String(key || '').split('-').map(Number);
    if (!year || !month || !day) return null;
    return normalizeDate(new Date(year, month - 1, day));
  };

  const escapeHtml = (value) => String(value || '').replace(/[&<>'"]/g, (char) => ({
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    "'": '&#39;',
    '"': '&quot;'
  }[char]));

  const formatDate = (date) => date.toLocaleDateString('ru-RU', {
    day: 'numeric',
    month: 'long',
    year: 'numeric'
  });

  const formatShortDate = (date) => date.toLocaleDateString('ru-RU', {
    day: 'numeric',
    month: 'short'
  });

  calendars.forEach((root) => {
    const grid = root.querySelector('[data-calendar-grid]');
    const monthNode = root.querySelector('[data-calendar-month]');
    const selectedNode = root.querySelector('[data-calendar-selected]');
    const eventsNode = root.querySelector('[data-calendar-events]');
    const prevBtn = root.querySelector('[data-calendar-prev]');
    const nextBtn = root.querySelector('[data-calendar-next]');
    const todayBtn = root.querySelector('[data-calendar-today]');
    if (!grid || !monthNode || !selectedNode || !eventsNode || !prevBtn || !nextBtn || !todayBtn) return;

    const events = [...root.querySelectorAll('[data-calendar-event]')]
      .map((node) => {
        const startDate = fromDateKey(node.dataset.date);
        let endDate = fromDateKey(node.dataset.endDate) || startDate;
        if (!startDate) return null;
        if (!endDate || endDate < startDate) endDate = startDate;

        return {
          date: node.dataset.date,
          endDate: node.dataset.endDate || node.dataset.date,
          startDate,
          endDate,
          time: node.dataset.time,
          title: node.dataset.title,
          url: node.dataset.url,
          format: node.dataset.format,
          location: node.dataset.location
        };
      })
      .filter((event) => event && event.date && event.title)
      .sort((a, b) => a.startDate - b.startDate || String(a.title).localeCompare(String(b.title), 'ru'));

    const eventsByDate = new Map();
    events.forEach((event) => {
      const cursor = normalizeDate(event.startDate);
      const endDate = normalizeDate(event.endDate);
      let guard = 0;

      while (cursor <= endDate && guard < 370) {
        const key = toDateKey(cursor);
        if (!eventsByDate.has(key)) eventsByDate.set(key, []);
        eventsByDate.get(key).push(event);
        cursor.setDate(cursor.getDate() + 1);
        guard += 1;
      }
    });

    eventsByDate.forEach((items) => {
      items.sort((a, b) => String(a.time || '').localeCompare(String(b.time || '')) || String(a.title).localeCompare(String(b.title), 'ru'));
    });

    const today = normalizeDate(new Date());
    const todayKey = toDateKey(today);
    const relevantEvent = events
      .filter((event) => event.endDate >= today)
      .sort((a, b) => {
        const aDate = a.startDate <= today && a.endDate >= today ? today : a.startDate;
        const bDate = b.startDate <= today && b.endDate >= today ? today : b.startDate;
        return aDate - bDate;
      })[0];

    const initialDate = relevantEvent
      ? (relevantEvent.startDate <= today && relevantEvent.endDate >= today ? today : relevantEvent.startDate)
      : today;

    let viewDate = initialDate;
    let selectedDate = initialDate;

    function firstEventInMonth(date) {
      const dates = [...eventsByDate.keys()]
        .map(fromDateKey)
        .filter((eventDate) => eventDate && eventDate.getFullYear() === date.getFullYear() && eventDate.getMonth() === date.getMonth())
        .sort((a, b) => a - b);
      return dates[0] || null;
    }

    function renderEvents(date) {
      const key = toDateKey(date);
      const dayEvents = eventsByDate.get(key) || [];
      selectedNode.textContent = formatDate(date);

      if (!events.length) {
        eventsNode.innerHTML = '<div class="calendar-empty">Пока нет опубликованных мероприятий. Добавь мероприятие в админке и поставь статус «Опубликовано».</div>';
        return;
      }

      if (!dayEvents.length) {
        eventsNode.innerHTML = '<div class="calendar-empty">На эту дату мероприятий пока нет. Выбери подсвеченный день или открой всю афишу.</div>';
        return;
      }

      eventsNode.innerHTML = dayEvents.map((event) => {
        const isRange = toDateKey(event.startDate) !== toDateKey(event.endDate);
        const range = isRange ? `${formatShortDate(event.startDate)} — ${formatShortDate(event.endDate)}` : '';
        const meta = [event.location, event.format, range].filter(Boolean).map(escapeHtml).join(' · ');
        const href = escapeHtml(event.url || '#');
        const timeLabel = isRange && key !== toDateKey(event.startDate) ? 'Идёт' : (event.time || 'Время уточняется');

        return `
          <article class="calendar-event-card">
            <span class="calendar-event-time">${escapeHtml(timeLabel)}</span>
            <h3><a href="${href}">${escapeHtml(event.title)}</a></h3>
            ${meta ? `<p>${meta}</p>` : ''}
          </article>
        `;
      }).join('');
    }

    function renderCalendar() {
      const year = viewDate.getFullYear();
      const month = viewDate.getMonth();
      const firstDay = new Date(year, month, 1);
      const startOffset = (firstDay.getDay() + 6) % 7;

      monthNode.textContent = `${monthNames[month]} ${year}`;
      grid.innerHTML = '';

      for (let index = 0; index < 42; index += 1) {
        const cellDate = normalizeDate(new Date(year, month, index - startOffset + 1));
        const key = toDateKey(cellDate);
        const dayEvents = eventsByDate.get(key) || [];
        const button = document.createElement('button');
        const isCurrentMonth = cellDate.getMonth() === month;
        const isSelected = key === toDateKey(selectedDate);

        button.type = 'button';
        button.className = 'calendar-day';
        button.dataset.date = key;
        button.innerHTML = `<span class="calendar-day-number">${cellDate.getDate()}</span>${dayEvents.length ? '<span class="calendar-event-dot" aria-hidden="true"></span>' : ''}`;
        button.setAttribute('aria-label', `${formatDate(cellDate)}${dayEvents.length ? `, мероприятий: ${dayEvents.length}` : ', мероприятий нет'}`);

        if (!isCurrentMonth) button.classList.add('is-muted');
        if (key === todayKey) button.classList.add('is-today');
        if (dayEvents.length) button.classList.add('is-event');
        if (isSelected) button.classList.add('is-selected');

        button.addEventListener('click', () => {
          selectedDate = cellDate;
          if (cellDate.getMonth() !== viewDate.getMonth() || cellDate.getFullYear() !== viewDate.getFullYear()) {
            viewDate = new Date(cellDate.getFullYear(), cellDate.getMonth(), 1);
          }
          renderCalendar();
          renderEvents(selectedDate);
        });

        grid.append(button);
      }
    }

    function setMonth(delta) {
      const nextMonth = new Date(viewDate.getFullYear(), viewDate.getMonth() + delta, 1);
      viewDate = nextMonth;
      selectedDate = firstEventInMonth(nextMonth) || normalizeDate(nextMonth);
      renderCalendar();
      renderEvents(selectedDate);
    }

    prevBtn.addEventListener('click', () => setMonth(-1));
    nextBtn.addEventListener('click', () => setMonth(1));
    todayBtn.addEventListener('click', () => {
      viewDate = today;
      selectedDate = today;
      renderCalendar();
      renderEvents(selectedDate);
    });

    renderCalendar();
    renderEvents(selectedDate);
  });
}

initEventCalendar();

// Колесо интересов на главной
function initInterestsWheel() {
  const wheelRoot = document.querySelector('[data-interests-wheel]');
  if (!wheelRoot) return;

  const disc = wheelRoot.querySelector('[data-wheel-disc]');
  const spinBtn = wheelRoot.querySelector('[data-wheel-spin]');
  const resetBtn = wheelRoot.querySelector('[data-wheel-reset]');
  const resultCard = wheelRoot.querySelector('[data-wheel-result]');
  const resultTitle = wheelRoot.querySelector('[data-wheel-title]');
  const resultDescription = wheelRoot.querySelector('[data-wheel-description]');
  const resultList = wheelRoot.querySelector('[data-wheel-list]');

  const sectors = [
    {
      name: 'Спорт',
      description: 'Тебе подойдут активные и командные форматы, где можно проявить себя, зарядиться энергией и найти новых друзей.',
      picks: ['Танцевальная студия', 'Командные тренировки', 'Районные турниры']
    },
    {
      name: 'Медиа и digital',
      description: 'Тебе близки визуал, съёмка, контент и цифровые проекты. Здесь можно пробовать, создавать и развивать свои идеи.',
      picks: ['Фото- и видеостудия', 'Медиа-клуб', 'Digital-мастерская']
    },
    {
      name: 'Творчество',
      description: 'Тебе подойдут направления, где можно раскрыть себя через сцену, музыку, арт и креативные форматы.',
      picks: ['Театральная студия', 'Вокальное направление', 'Арт-мастерская']
    },
    {
      name: 'Волонтёрство',
      description: 'Тебе может быть интересно участвовать в полезных инициативах, помогать другим и становиться частью значимых проектов.',
      picks: ['Доброцентр', 'Волонтёрские акции', 'Социальные инициативы']
    },
    {
      name: 'Интеллект и развитие',
      description: 'Тебе подойдут форматы, где можно развивать мышление, навыки общения, лидерство и собственные проекты.',
      picks: ['Дискуссионный клуб', 'Проектная лаборатория', 'Образовательные интенсивы']
    },
    {
      name: 'Мероприятия',
      description: 'Тебе ближе динамика, встречи, фестивали и яркие события, где постоянно происходит что-то новое.',
      picks: ['Молодёжные фестивали', 'Районные события', 'Тематические программы']
    }
  ];

  let currentRotation = 0;

  function showResult(sector) {
    resultTitle.textContent = sector.name;
    resultDescription.textContent = sector.description;
    resultList.innerHTML = sector.picks.map((item) => `<li>${item}</li>`).join('');
    resultCard.classList.remove('hidden');
    resetBtn.classList.remove('hidden');
  }

  spinBtn.addEventListener('click', () => {
    const index = Math.floor(Math.random() * sectors.length);
    const segment = 360 / sectors.length;
    const centerOffset = index * segment;
    const spins = 5 + Math.floor(Math.random() * 3);
    currentRotation += spins * 360 + (360 - centerOffset);

    spinBtn.disabled = true;
    resetBtn.classList.add('hidden');
    resultCard.classList.add('hidden');
    disc.style.transform = `rotate(${currentRotation}deg)`;

    setTimeout(() => {
      showResult(sectors[index]);
      spinBtn.disabled = false;
    }, 4300);
  });

  resetBtn.addEventListener('click', () => {
    resultCard.classList.add('hidden');
    resetBtn.classList.add('hidden');
  });
}

initInterestsWheel();

// Обратная связь
const feedbackForms = document.querySelectorAll('[data-feedback-form]');
feedbackForms.forEach((form) => {
  const message = form.querySelector('[data-form-message]');
  form.addEventListener('submit', (event) => {
    if (form.dataset.serverForm === 'true') { return; }
    event.preventDefault();
    if (message) {
      message.textContent = 'Спасибо! Ваше обращение принято. Специалист свяжется с вами в рабочее время.';
    }
    form.reset();
  });
});
