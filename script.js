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
    const centerOffset = index * segment + segment / 2;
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

// Построение маршрута из блока с Яндекс Картой на главной
function initRouteBuilder() {
  const root = document.querySelector('[data-route-builder]');
  if (!root) return;

  const fromInput = root.querySelector('[data-route-from]');
  const toSelect = root.querySelector('[data-route-to]');
  const submitButton = root.querySelector('[data-route-submit]');
  const status = root.querySelector('[data-route-status]');

  if (!fromInput || !toSelect || !submitButton) return;

  function setStatus(message, type) {
    if (!status) return;
    status.textContent = message;
    status.classList.toggle('is-error', type === 'error');
    status.classList.toggle('is-success', type === 'success');
  }

  function buildRoute() {
    const from = fromInput.value.trim();
    const to = toSelect.value.trim();

    if (!from) {
      setStatus('Введите точку отправления: адрес, метро или ориентир.', 'error');
      fromInput.focus();
      return;
    }
    if (!to) {
      setStatus('Выберите клуб или площадку из списка.', 'error');
      toSelect.focus();
      return;
    }

    const routeUrl = `https://yandex.ru/maps/?rtext=${encodeURIComponent(from)}~${encodeURIComponent(to)}&rtt=auto`;
    setStatus('Открываем маршрут в Яндекс Картах…', 'success');
    window.open(routeUrl, '_blank', 'noopener');
  }

  submitButton.addEventListener('click', buildRoute);
  fromInput.addEventListener('keydown', (event) => {
    if (event.key === 'Enter') {
      event.preventDefault();
      buildRoute();
    }
  });
}

initRouteBuilder();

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
