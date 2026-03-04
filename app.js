(function () {
  const SCENES = [
    {
      id: 's1',
      idx: 1,
      title: 'Valentina despierta',
      guide: 'Sugerencia: marcar /p/ con las sílabas “pa-pe-pi-po-pu” mientras cae el pétalo.',
      baseImg: 'assets/img/s1_base.svg',
      overlayGif: 'assets/gif/s1_p_petalo_02.gif',
      overlayStatic: 'assets/img/s1_frame.png',
      phoneme: 'p',
      level: 'sílabas',
      chips: ['pa', 'pe', 'pi', 'po', 'pu']
    },
    {
      id: 's2',
      idx: 2,
      title: 'Parque y piedras',
      guide: 'Sugerencia: enfatizar /p/ en “parque, pasa, piedras, pequeñas” mientras rebotan.',
      baseImg: 'assets/img/s2_base.svg',
      overlayGif: 'assets/gif/s2_p_piedras_rebote.gif',
      overlayStatic: 'assets/img/s2_frame.png',
      phoneme: 'p',
      level: 'palabras',
      chips: ['parque', 'pasa', 'piedras', 'pequeñas']
    },
    {
      id: 's3',
      idx: 3,
      title: 'Pétalos en el cielo',
      guide: 'Sugerencia: usar el flujo de pétalos como “pulso” para frases con /p/ (ritmo y pausas).',
      baseImg: 'assets/img/s3_base.svg',
      overlayGif: 'assets/gif/s3_p_petalos_flotan.gif',
      overlayStatic: 'assets/img/s3_frame.png',
      phoneme: 'p',
      level: 'frases',
      chips: ['Pablo pone pétalos', 'Pepa pinta pétalos', 'Pedro prepara pétalos']
    }
  ];

  const sceneIndicator = document.getElementById('sceneIndicator');
  const sceneBase = document.getElementById('sceneBase');
  const overlayImg = document.getElementById('overlayImg');
  const guide = document.getElementById('guide');

  const btnPrev = document.getElementById('btnPrev');
  const btnNext = document.getElementById('btnNext');
  const overlayMode = document.getElementById('overlayMode');
  const guideMode = document.getElementById('guideMode');

  const phoneticTitle = document.getElementById('phoneticTitle');
  const chipsContainer = document.getElementById('chipsContainer');

  const state = { cur: 0 };

  initScene(0);
  bindEvents();

  function initScene(idx) {
    state.cur = idx;
    const sc = SCENES[state.cur];

    sceneIndicator.textContent = `Escena ${sc.idx}/3 · “${sc.title}”`;

    sceneBase.src = sc.baseImg;
    sceneBase.alt = altByScene(sc);
    setOverlayImage();

    guide.textContent = sc.guide;
    guide.style.display = (guideMode.value === 'show') ? '' : 'none';

    phoneticTitle.textContent = `Objetivo fonético: /${sc.phoneme}/ — ${sc.level}`;
    renderChips(sc.chips);
  }

  function altByScene(sc) {
    if (sc.id === 's1') return 'Valentina al amanecer; pétalo descendiendo';
    if (sc.id === 's2') return 'Valentina en el parque con piedras pequeñas';
    if (sc.id === 's3') return 'Cielo con varios pétalos flotando';
    return 'Escena del cuento';
  }

  function setOverlayImage() {
    const sc = SCENES[state.cur];
    const mode = overlayMode.value;

    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      overlayImg.src = sc.overlayStatic;
      overlayImg.style.display = '';
      overlayImg.setAttribute('aria-hidden', 'false');
      return;
    }

    if (mode === 'on') {
      overlayImg.src = sc.overlayGif;
      overlayImg.style.display = '';
      overlayImg.setAttribute('aria-hidden', 'false');
    } else if (mode === 'static') {
      overlayImg.src = sc.overlayStatic;
      overlayImg.style.display = '';
      overlayImg.setAttribute('aria-hidden', 'false');
    } else {
      overlayImg.style.display = 'none';
      overlayImg.setAttribute('aria-hidden', 'true');
    }
  }

  function renderChips(items) {
    chipsContainer.innerHTML = '';
    items.forEach(txt => {
      const span = document.createElement('span');
      span.className = 'chip';
      span.textContent = txt;
      chipsContainer.appendChild(span);
    });
  }

  function bindEvents() {
    btnPrev.addEventListener('click', () => {
      const idx = Math.max(0, state.cur - 1);
      initScene(idx);
    });
    btnNext.addEventListener('click', () => {
      const idx = Math.min(2, state.cur + 1);
      initScene(idx);
    });

    overlayMode.addEventListener('change', setOverlayImage);

    guideMode.addEventListener('change', () => {
      guide.style.display = (guideMode.value === 'show') ? '' : 'none';
    });
  }
})();