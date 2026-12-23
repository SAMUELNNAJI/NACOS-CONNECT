/* Home-page behaviour: feed, search, theme, menus, hero carousel, post modal. */
const photoSet = [12, 45, 47, 11, 32, 5, 14, 25, 49, 16, 33, 52];
/* Icons in the exact order of the sidebar anchors */
const navIcons = ['house', 'compass', 'message-circle', 'bell', 'users-round', 'users', 'calendar-days', 'store', 'bookmark', 'settings', 'circle-help'];

const staticPosts = [
  { author: 'Amaka Nwosu', avatar: 44, department: 'Software Engineering', ago: '35m ago',
    content: 'Small steps every day become big wins. Just completed my first web portfolio!',
    tags: '#NACOSite #BuildInPublic #WebDevelopment', image: 'photo-1498050108023-c5249f4df085', likes: 128, comments: 18, shares: 6 },
  { author: 'Ibrahim Musa', avatar: 15, department: 'Computer Science', ago: '1h ago',
    content: 'Code, coffee, and a little patience. That is the plan for this week. What are you building?',
    tags: '#NACOS #CodingLife #StudentDeveloper', image: 'photo-1519389950473-47ba0277781c', likes: 94, comments: 22, shares: 9 },
  { author: 'Chisom Eze', avatar: 32, department: 'Cybersecurity', ago: '2h ago',
    content: 'Reminder: learn security the right way, practise in your own lab, and always protect people’s data.',
    tags: '#CyberSecurity #LearnResponsibly #NACOSite', image: 'photo-1550751827-4bd374c3f58b', likes: 203, comments: 31, shares: 17 },
  { author: 'Tunde Akin', avatar: 13, department: 'Data Science', ago: '3h ago',
    content: 'Our study group is meeting at the library by 4pm. Bring your questions and let’s work through them together.',
    tags: '#StudyTogether #DataScience #CampusLife', image: 'photo-1521737711867-e3b97375f902', likes: 76, comments: 14, shares: 4 },
  { author: 'Adaobi Okafor', avatar: 49, department: 'Computer Science', ago: '4h ago',
    content: 'The best part of tech is building things that make everyday life a bit easier. Keep creating!',
    tags: '#TechForGood #NACOSite #Innovation', image: 'photo-1516321318423-f06f85e504b3', likes: 167, comments: 26, shares: 12 },
  { author: 'Emeka Chukwu', avatar: 60, department: 'Networking', ago: '5h ago',
    content: 'Lab session was a success. We finally got the network topology working end to end.',
    tags: '#Networking #HandsOnLearning #PolyLife', image: 'photo-1558494949-ef010cbdcc31', likes: 82, comments: 11, shares: 3 },
  { author: 'Zainab Bello', avatar: 25, department: 'Information Technology', ago: '6h ago',
    content: 'Freshers, ask questions, find your people, and enjoy the journey. There is room for everyone here.',
    tags: '#Freshers #OneNACOSOneNaija #Community', image: 'photo-1529156069898-49953e39b3ac', likes: 241, comments: 42, shares: 28 },
  { author: 'David Techie', avatar: 12, department: 'Computer Science', ago: '8h ago',
    content: 'A quick reminder to back up your projects before you start experimenting. Future you will be grateful.',
    tags: '#DeveloperTips #Git #NACOSite', image: 'photo-1515879218367-8466d910aaa4', likes: 119, comments: 16, shares: 21 },
  { author: 'Precious Daniel', avatar: 45, department: 'Software Engineering', ago: '10h ago',
    content: 'Designing with accessibility in mind is not extra work. It is how we make the web better for everyone.',
    tags: '#Accessibility #Design #WebDevelopment', image: 'photo-1559028012-481c04fa702d', likes: 153, comments: 19, shares: 11 },
  { author: 'Chinaza Okonkwo', avatar: 11, department: 'Computer Science', ago: '12h ago',
    content: 'Proud of everyone who showed up for the tech community meetup today. The ideas were brilliant!',
    tags: '#TechCommunity #NACOS #OneNACOSOneNaija', image: 'photo-1517248135467-4c7edcad34c4', likes: 187, comments: 27, shares: 15 }
];

function makeElement(tag, className, text) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  if (text !== undefined) element.textContent = text;
  return element;
}

function currentUserName() {
  return (document.querySelector('.profile-summary b') || {}).textContent || 'You';
}

function currentUserDepartment() {
  return (document.querySelector('.profile-summary small') || {}).textContent || 'NACOS';
}

function createPostCard(post) {
  const article = makeElement('article', 'feed card');
  article.style.order = '5';  /* keeps JS-injected posts after hero/stories/composer on mobile */
  const header = makeElement('div', 'post-header');
  const avatar = post.avatarUrl
    ? makeElement('img', 'avatar')
    : makeElement('span', 'avatar profile-icon');
  if (post.avatarUrl) {
    avatar.src = post.avatarUrl;
    avatar.alt = `${post.author}'s profile`;
  } else {
    avatar.setAttribute('aria-label', `${post.author}'s profile`);
    const icon = makeElement('i');
    icon.dataset.lucide = 'user-round';
    avatar.appendChild(icon);
  }

  const authorBlock = makeElement('div');
  const name = makeElement('h2', '', post.author);
  name.append(makeElement('span', 'verified'));
  const badge = makeElement('i');
  badge.dataset.lucide = 'badge-check';
  name.lastChild.append(badge);
  const meta = makeElement('small', '', `${post.ago} • ${post.department}`);
  authorBlock.append(name, meta);
  header.append(avatar, authorBlock, makeElement('strong', '', '•••'));

  const paragraph = makeElement('p');
  paragraph.append(document.createTextNode(post.content));
  paragraph.append(document.createElement('br'));
  paragraph.append(makeElement('a', '', post.tags));
  if (post.eventText) {
    const eventLine = makeElement('span', '', ' ' + post.eventText);
    eventLine.style.cssText = 'display:block;margin-top:4px;font-size:13px;color:#087832;font-weight:800';
    paragraph.append(eventLine);
  }

  let image;
  if (post.imageUrl || post.image) {
    image = makeElement('img', 'post-image');
    image.src = post.imageUrl || `https://images.unsplash.com/${post.image}?auto=format&fit=crop&w=1200&q=85`;
    image.alt = `Photo shared by ${post.author}`;
    image.loading = 'lazy';
  }

  const engagement = makeElement('div', 'engagement');
  engagement.append(
    makeElement('span', '', `❤️ ${post.likes}`),
    makeElement('span', '', `${post.comments} comments  ${post.shares} shares`)
  );

  const actions = makeElement('div', 'feed-actions');
  [['thumbs-up', 'Like'], ['message-circle', 'Comment'], ['forward', 'Share'], ['bookmark', 'Save']].forEach(([icon, label]) => {
    const button = makeElement('button');
    const iconElement = makeElement('i');
    iconElement.dataset.lucide = icon;
    button.append(iconElement, makeElement('span', '', label));
    actions.append(button);
  });
  const more = makeElement('button');
  more.setAttribute('aria-label', 'More actions');
  const moreIcon = makeElement('i');
  moreIcon.dataset.lucide = 'ellipsis';
  more.append(moreIcon);
  actions.append(more);

  article.append(header, paragraph);
  if (image) article.append(image);
  article.append(engagement, actions);
  return article;
}

function setTheme(theme) {
  const isDark = theme === 'dark';
  document.documentElement.dataset.theme = isDark ? 'dark' : 'light';
  document.querySelectorAll('.theme-toggle').forEach(toggle => {
    toggle.setAttribute('aria-label', isDark ? 'Switch to light mode' : 'Switch to dark mode');
    toggle.title = isDark ? 'Switch to light mode' : 'Switch to dark mode';
    const icon = makeElement('i');
    icon.dataset.lucide = isDark ? 'sun' : 'moon';
    toggle.replaceChildren(icon);
  });
  document.querySelectorAll('.mobile-theme-toggle').forEach(toggle => {
    const label = isDark ? 'Switch to light mode' : 'Switch to dark mode';
    toggle.setAttribute('aria-label', label);
    toggle.title = label;
    const text = toggle.querySelector('span');
    if (text) text.textContent = isDark ? 'Light mode' : 'Dark mode';
    const icon = makeElement('i');
    icon.dataset.lucide = isDark ? 'sun' : 'moon';
    toggle.querySelectorAll('i, svg').forEach(el => el.remove());
    toggle.prepend(icon);
  });
  window.lucide?.createIcons({ attrs: { 'stroke-width': 2.5, width: null, height: null } });
  try {
    localStorage.setItem('nacos-theme', isDark ? 'dark' : 'light');
  } catch (error) {
    console.warn('Could not save the NACOS Connect theme preference.', error);
  }
}

function filterPosts(query) {
  const normalizedQuery = query.trim().toLocaleLowerCase();
  const posts = [...document.querySelectorAll('.feed')];
  let visibleCount = 0;
  posts.forEach(post => {
    const matches = post.textContent.toLocaleLowerCase().includes(normalizedQuery);
    post.hidden = !matches;
    if (matches) visibleCount += 1;
  });
  const notice = document.querySelector('.search-empty');
  if (notice) {
    notice.hidden = !normalizedQuery || visibleCount > 0;
    notice.textContent = `No posts found for “${query.trim()}”. Try another name, topic, or hashtag.`;
  }
}

function initializeHeroCarousel() {
  const hero = document.querySelector('.hero');
  if (!hero) return;
  const slides = [...hero.querySelectorAll('.hero-background')];
  const dots = [...hero.querySelectorAll('.hero-dot')];
  if (!slides.length || slides.length !== dots.length) return;

  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  let activeIndex = slides.findIndex(slide => slide.classList.contains('is-active'));
  if (activeIndex < 0) activeIndex = 0;
  let timer;

  const showSlide = index => {
    const nextIndex = index % slides.length;
    if (nextIndex === activeIndex) return;
    slides[activeIndex].classList.remove('is-active');
    dots[activeIndex].classList.remove('is-active');
    dots[activeIndex].setAttribute('aria-pressed', 'false');
    activeIndex = nextIndex;
    slides[activeIndex].classList.add('is-active');
    dots[activeIndex].classList.add('is-active');
    dots[activeIndex].setAttribute('aria-pressed', 'true');
  };

  const stopRotation = () => { window.clearInterval(timer); timer = undefined; };
  const startRotation = () => {
    stopRotation();
    if (reducedMotion.matches || document.hidden || hero.matches(':hover') || hero.contains(document.activeElement)) return;
    timer = window.setInterval(() => showSlide((activeIndex + 1) % slides.length), 6000);
  };

  dots.forEach((dot, index) => dot.addEventListener('click', () => { showSlide(index); startRotation(); }));
  hero.addEventListener('mouseenter', stopRotation);
  hero.addEventListener('mouseleave', startRotation);
  hero.addEventListener('focusin', stopRotation);
  hero.addEventListener('focusout', startRotation);
  document.addEventListener('visibilitychange', startRotation);
  reducedMotion.addEventListener('change', startRotation);
  startRotation();
}

function initializeMobileHeader() {
  const header = document.querySelector('main > header');
  if (!header) return;
  const mobileViewport = window.matchMedia('(max-width: 760px)');
  let previousScrollY = window.scrollY;
  let updateScheduled = false;

  const updateHeaderVisibility = () => {
    updateScheduled = false;
    const currentScrollY = window.scrollY;
    if (!mobileViewport.matches || currentScrollY <= header.offsetHeight || header.contains(document.activeElement)) {
      header.classList.remove('is-hidden-on-scroll');
    } else if (currentScrollY > previousScrollY) {
      header.classList.add('is-hidden-on-scroll');
    } else if (currentScrollY < previousScrollY) {
      header.classList.remove('is-hidden-on-scroll');
    }
    previousScrollY = currentScrollY;
  };

  const scheduleHeaderUpdate = () => {
    if (updateScheduled) return;
    updateScheduled = true;
    window.requestAnimationFrame(updateHeaderVisibility);
  };

  window.addEventListener('scroll', scheduleHeaderUpdate, { passive: true });
  window.addEventListener('resize', scheduleHeaderUpdate);
  mobileViewport.addEventListener('change', () => {
    previousScrollY = window.scrollY;
    header.classList.remove('is-hidden-on-scroll');
  });
}

function initializeProfileMenu() {
  const profileMenu = document.querySelector('.profile-menu');
  const profileTrigger = document.querySelector('.profile-trigger');
  if (!profileMenu || !profileTrigger) return;
  profileTrigger.addEventListener('click', event => {
    event.stopPropagation();
    profileMenu.classList.toggle('open');
  });
  document.addEventListener('click', event => {
    if (!profileMenu.contains(event.target)) profileMenu.classList.remove('open');
  });
}

function initializeSidebarToggle() {
  const menuToggle = document.querySelector('.menu-toggle');
  const sidebar = document.querySelector('.sidebar');
  if (!menuToggle || !sidebar) return;
  menuToggle.addEventListener('click', () => sidebar.classList.toggle('open'));
}

function initializeMoreMenu() {
  const moreToggle = document.querySelector('.more-toggle');
  const moreMenu = document.querySelector('.more-menu');
  if (!moreToggle || !moreMenu) return;
  const setMoreMenuOpen = isOpen => {
    moreMenu.classList.toggle('open', isOpen);
    moreToggle.setAttribute('aria-expanded', String(isOpen));
    moreToggle.classList.toggle('active', isOpen);
  };
  moreToggle.addEventListener('click', event => {
    event.preventDefault();
    setMoreMenuOpen(!moreMenu.classList.contains('open'));
  });
  moreMenu.addEventListener('click', event => {
    const item = event.target.closest('button[data-section]');
    if (!item) return;
    document.querySelectorAll('.sidebar nav a').forEach(link => {
      link.classList.toggle('active', link.dataset.section === item.dataset.section);
    });
    moreToggle.classList.add('active');
    setMoreMenuOpen(false);
  });
  document.addEventListener('click', event => {
    if (!moreMenu.contains(event.target) && !moreToggle.contains(event.target)) setMoreMenuOpen(false);
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape') setMoreMenuOpen(false);
  });
}

function initializeNavIcons() {
  document.querySelectorAll('.sidebar nav a').forEach((link, index) => {
    const icon = navIcons[index];
    if (!icon) return;
    const iconElement = link.querySelector('i');
    if (iconElement) iconElement.dataset.lucide = icon;
  });
}

function initializeSidebarActiveState() {
  document.querySelectorAll('.sidebar nav a').forEach(link => {
    link.addEventListener('click', () => {
      document.querySelector('.sidebar nav .active')?.classList.remove('active');
      link.classList.add('active');
    });
  });
}

function initializeStaticFeed() {
  const main = document.querySelector('main');
  const firstPost = document.querySelector('.feed');
  if (!main || !firstPost) return;
  let insertionPoint = firstPost.nextSibling;
  staticPosts.forEach(post => {
    const card = createPostCard(post);
    main.insertBefore(card, insertionPoint);
    insertionPoint = card.nextSibling;
  });
  const emptyNotice = makeElement('p', 'search-empty');
  emptyNotice.hidden = true;
  emptyNotice.style.order = '6';
  main.append(emptyNotice);
}

function initializeSearch(searchInputOnChange) {
  const search = document.querySelector('.search');
  const searchInput = search?.querySelector('input');
  if (!search || !searchInput) return;
  search.addEventListener('click', () => {
    if (window.matchMedia('(max-width: 760px)').matches) {
      search.classList.add('expanded');
      searchInput.focus();
    }
  });
  searchInput.addEventListener('input', () => filterPosts(searchInput.value));
  document.addEventListener('click', event => {
    if (!search.contains(event.target) && !searchInput.value) search.classList.remove('expanded');
  });
  return searchInput;
}

function initializeTheme() {
  const themeToggles = document.querySelectorAll('.theme-toggle,.mobile-theme-toggle');
  if (!themeToggles.length) return;
  themeToggles.forEach(toggle => toggle.addEventListener('click', () => {
    setTheme(document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark');
  }));
  try {
    setTheme(localStorage.getItem('nacos-theme') || 'light');
  } catch (error) {
    console.warn('Could not restore the NACOS Connect theme preference.', error);
    setTheme('light');
  }
}

function initializeHomePostModal(searchInput) {
  const homeModal = document.getElementById('homePostModal');
  if (!homeModal) return;

  const panels = { photo: 'hmPhotoPanel', video: 'hmPhotoPanel', feeling: 'hmFeelingPanel', event: 'hmEventPanel' };
  let activePanel = null;

  const openHomePostModal = panel => {
    homeModal.style.display = 'flex';
    document.body.style.overflow = 'hidden';
    document.getElementById('hmPostText').focus();
    if (panel) activatePanel(panel);
    window.lucide?.createIcons({ attrs: { 'stroke-width': 2.5, width: null, height: null } });
  };

  const closeHomePostModal = () => {
    homeModal.style.display = 'none';
    document.body.style.overflow = '';
  };

  const promptEl = document.getElementById('homePrompt');
  promptEl?.addEventListener('click', () => openHomePostModal());

  document.querySelector('.post')?.addEventListener('click', () => openHomePostModal());

  document.querySelectorAll('[data-open-post]').forEach(span => {
    span.addEventListener('click', () => openHomePostModal(span.dataset.openPost));
  });

  document.getElementById('closeHomeModal').addEventListener('click', closeHomePostModal);
  homeModal.addEventListener('click', event => { if (event.target === homeModal) closeHomePostModal(); });
  document.addEventListener('keydown', event => { if (event.key === 'Escape') closeHomePostModal(); });
  const videoLimitModal = document.getElementById('videoLimitModal');
  const closeVideoLimitModal = () => { if (videoLimitModal) videoLimitModal.style.display = 'none'; };
  document.getElementById('closeVideoLimitModal')?.addEventListener('click', closeVideoLimitModal);
  document.getElementById('videoLimitOk')?.addEventListener('click', closeVideoLimitModal);
  videoLimitModal?.addEventListener('click', event => { if (event.target === videoLimitModal) closeVideoLimitModal(); });
  const postErrorModal = document.getElementById('postErrorModal');
  const postErrorMessage = document.getElementById('postErrorMessage');
  const showPostError = (message, title = 'Could not post video') => {
    const titleEl = document.getElementById('postErrorTitle');
    if (titleEl) titleEl.textContent = title;
    if (postErrorMessage) postErrorMessage.textContent = message;
    if (postErrorModal) postErrorModal.style.display = 'flex';
  };
  const closePostError = () => { if (postErrorModal) postErrorModal.style.display = 'none'; };
  document.getElementById('closePostErrorModal')?.addEventListener('click', closePostError);
  document.getElementById('postErrorOk')?.addEventListener('click', closePostError);
  postErrorModal?.addEventListener('click', event => { if (event.target === postErrorModal) closePostError(); });

  const activatePanel = name => {
    const target = name === 'video' ? 'photo' : name;
    if (activePanel === name) {
      document.getElementById(panels[target])?.style.setProperty('display', 'none');
      document.querySelectorAll('.hm-attach').forEach(button => button.classList.remove('active'));
      activePanel = null;
      return;
    }
    Object.values(panels).forEach(id => {
      const el = document.getElementById(id);
      if (el) el.style.display = 'none';
    });
    document.querySelectorAll('.hm-attach').forEach(button => button.classList.remove('active'));
    const panelEl = document.getElementById(panels[target]);
    if (panelEl) { panelEl.style.display = ''; activePanel = name; }
    document.querySelector(`.hm-attach[data-panel="${name}"]`)?.classList.add('active');
    const photoInput = document.getElementById('hmPhotoFileInput');
    if (photoInput) photoInput.accept = name === 'video' ? 'video/*' : 'image/*';
    const panelHeading = document.querySelector('#hmPhotoPanel .fb-panel-head span');
    if (panelHeading) panelHeading.textContent = name === 'video' ? 'Add Video' : 'Add Photo';
    if (target === 'feeling') document.getElementById('hmFeelingPanel')?.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  };

  document.querySelectorAll('.hm-attach').forEach(button => {
    button.addEventListener('click', () => activatePanel(button.dataset.panel));
  });

  const hmText = document.getElementById('hmPostText');
  const hmSubmit = document.getElementById('hmSubmitBtn');
  const hmPhotoDropZone = document.getElementById('hmPhotoDropZone');
  const hmPhotoFileInput = document.getElementById('hmPhotoFileInput');
  const hmPhotoDropInner = document.getElementById('hmPhotoDropInner');
  const hmPhotoPreview = document.getElementById('hmPhotoPreview');
  const hmVideoPreview = document.getElementById('hmVideoPreview');
  const hmPhotoUrl = document.getElementById('hmPhotoUrl');
  let selectedPhotoFile = null;
  let selectedPreviewUrl = null;

  const clearSelectedPreviewUrl = () => {
    if (selectedPreviewUrl) {
      URL.revokeObjectURL(selectedPreviewUrl);
      selectedPreviewUrl = null;
    }
  };

  const updateHmSubmitState = () => {
    const hasText = !!hmText.value.trim();
    const hasFile = !!selectedPhotoFile;
    const hasUrl = !!hmPhotoUrl?.value.trim();
    const hasEvent = !!document.getElementById('hmEventTitle')?.value.trim();
    const ready = hasText || hasFile || hasUrl || hasEvent;
    hmSubmit.disabled = !ready;
    hmSubmit.style.opacity = ready ? '1' : '.45';
    hmSubmit.style.cursor = ready ? 'pointer' : 'not-allowed';
  };

  hmPhotoDropZone?.addEventListener('click', e => {
    if (e.target !== hmPhotoFileInput) hmPhotoFileInput?.click();
  });
  hmPhotoFileInput?.addEventListener('click', e => e.stopPropagation());
  hmPhotoFileInput?.addEventListener('change', () => {
    const file = hmPhotoFileInput.files?.[0];
    if (!file) return;
    selectedPhotoFile = file;
    clearSelectedPreviewUrl();
    selectedPreviewUrl = URL.createObjectURL(file);
    const isVideo = file.type.startsWith('video/');
    if (isVideo) {
      hmPhotoPreview.style.display = 'none';
      hmPhotoPreview.removeAttribute('src');
      hmVideoPreview.src = selectedPreviewUrl;
      hmVideoPreview.style.display = 'block';
      hmVideoPreview.load();
    } else {
      hmVideoPreview.pause?.();
      hmVideoPreview.removeAttribute('src');
      hmVideoPreview.style.display = 'none';
      hmPhotoPreview.src = selectedPreviewUrl;
      hmPhotoPreview.style.display = 'block';
    }
    if (hmPhotoDropInner) hmPhotoDropInner.style.display = 'none';
    updateHmSubmitState();
  });

  document.getElementById('hmClearPhoto')?.addEventListener('click', () => {
    selectedPhotoFile = null;
    clearSelectedPreviewUrl();
    if (hmPhotoFileInput) hmPhotoFileInput.value = '';
    if (hmPhotoUrl) hmPhotoUrl.value = '';
    if (hmPhotoPreview) { hmPhotoPreview.src = ''; hmPhotoPreview.style.display = 'none'; }
    if (hmVideoPreview) { hmVideoPreview.pause?.(); hmVideoPreview.removeAttribute('src'); hmVideoPreview.load?.(); hmVideoPreview.style.display = 'none'; }
    if (hmPhotoDropInner) hmPhotoDropInner.style.display = '';
    updateHmSubmitState();
  });

  document.getElementById('hmPhotoPreviewBtn')?.addEventListener('click', () => {
    const url = hmPhotoUrl?.value.trim();
    if (url) {
      selectedPhotoFile = null;
      if (hmPhotoFileInput) hmPhotoFileInput.value = '';
      hmPhotoPreview.src = url;
      hmPhotoPreview.style.display = 'block';
      hmVideoPreview?.pause?.();
      if (hmVideoPreview) { hmVideoPreview.removeAttribute('src'); hmVideoPreview.style.display = 'none'; }
      if (hmPhotoDropInner) hmPhotoDropInner.style.display = 'none';
      updateHmSubmitState();
    }
  });

  /* Event photo picker */
  const eventImageInput = document.getElementById('hmEventImage');
  const eventImagePreview = document.getElementById('hmEventImagePreview');
  const eventImageButton = document.getElementById('hmEventImageBtn');
  eventImageButton?.addEventListener('click', () => eventImageInput?.click());
  eventImageInput?.addEventListener('change', () => {
    const file = eventImageInput.files && eventImageInput.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = event => {
      eventImagePreview.src = event.target.result;
      eventImagePreview.style.display = 'block';
    };
    reader.readAsDataURL(file);
  });

  document.querySelectorAll('.hm-feeling').forEach(button => {
    button.addEventListener('click', () => {
      document.getElementById('hmFeelingEmoji').textContent = button.dataset.emoji;
      document.getElementById('hmFeelingLabel').textContent = button.dataset.label;
      document.getElementById('hmFeelingChip').style.display = '';
      document.getElementById('hmFeelingPanel').style.display = 'none';
      document.querySelector('.hm-attach[data-panel="feeling"]')?.classList.remove('active');
      activePanel = null;
      window.lucide?.createIcons({ attrs: { 'stroke-width': 2.5, width: null, height: null } });
    });
  });

  document.getElementById('hmClearFeeling')?.addEventListener('click', () => {
    document.getElementById('hmFeelingChip').style.display = 'none';
    document.getElementById('hmFeelingEmoji').textContent = '';
    document.getElementById('hmFeelingLabel').textContent = '';
  });

  hmText.addEventListener('input', updateHmSubmitState);
  hmPhotoUrl?.addEventListener('input', updateHmSubmitState);
  document.getElementById('hmEventTitle')?.addEventListener('input', updateHmSubmitState);

  const submitHomePost = async () => {
    const content = hmText.value.trim();
    const photoUrl = hmPhotoUrl?.value.trim() || '';
    const eventTitle = document.getElementById('hmEventTitle')?.value.trim() || '';
    if (!content && !selectedPhotoFile && !photoUrl && !eventTitle) return;

    const feelingEmoji = document.getElementById('hmFeelingEmoji').textContent;
    const feelingLabel = document.getElementById('hmFeelingLabel').textContent;
    const eventDate = document.getElementById('hmEventDate')?.value || '';
    const eventLocation = document.getElementById('hmEventLocation')?.value.trim() || '';
    const audience = document.getElementById('hmAudienceSelect')?.value || 'public';

    const fd = new FormData();
    fd.append('content', content);
    fd.append('audience', audience);
    if (selectedPhotoFile) {
      fd.append('image', selectedPhotoFile);
      fd.append('post_type', selectedPhotoFile.type?.startsWith('video/') ? 'video' : 'photo');
    } else if (eventImageInput?.files?.[0]) {
      fd.append('image', eventImageInput.files[0]);
      fd.append('post_type', 'event');
    } else if (photoUrl) {
      fd.append('image_url', photoUrl);
      fd.append('post_type', 'photo');
    } else {
      fd.append('post_type', eventTitle ? 'event' : 'text');
    }
    if (feelingEmoji && feelingLabel) {
      fd.append('feeling_emoji', feelingEmoji);
      fd.append('feeling_label', feelingLabel);
    }
    if (eventTitle) {
      fd.append('event_title', eventTitle);
      if (eventDate) fd.append('event_date', eventDate);
      if (eventLocation) fd.append('event_location', eventLocation);
    }

    hmSubmit.disabled = true;
    hmSubmit.textContent = 'Posting…';

    try {
      const res = await fetch(window.POST_CREATE_URL, {
        method: 'POST',
        headers: {
          'X-CSRFToken': window.CSRF_TOKEN || '',
          'X-Requested-With': 'XMLHttpRequest',
        },
        body: fd,
      });
      const responseText = await res.text();
      let data;
      try {
        data = JSON.parse(responseText);
      } catch (parseError) {
        const statusText = res.statusText ? ` ${res.statusText}` : '';
        const htmlTitle = responseText.match(/<title[^>]*>(.*?)<\/title>/i)?.[1]?.replace(/<[^>]+>/g, '').trim();
        const htmlHeading = responseText.match(/<h[1-6][^>]*>(.*?)<\/h[1-6]>/i)?.[1]?.replace(/<[^>]+>/g, '').trim();
        const detail = htmlTitle || htmlHeading || 'The server returned an unreadable error response.';
        throw new Error(`Server returned ${res.status}${statusText}. ${detail}`);
      }
      if (data.ok) {
        const postEl = window.NacosPosts.createPostCard(data.post);
        const container = document.getElementById('postsContainer');
        container.querySelector('.empty-feed-card')?.remove();
        const firstFeed = container.querySelector('.feed');
        if (firstFeed) container.insertBefore(postEl, firstFeed);
        else container.appendChild(postEl);

        hmText.value = '';
        selectedPhotoFile = null;
        clearSelectedPreviewUrl();
        if (hmPhotoFileInput) hmPhotoFileInput.value = '';
        if (hmPhotoUrl) hmPhotoUrl.value = '';
        if (hmPhotoPreview) { hmPhotoPreview.src = ''; hmPhotoPreview.style.display = 'none'; }
        if (hmVideoPreview) { hmVideoPreview.pause?.(); hmVideoPreview.removeAttribute('src'); hmVideoPreview.load?.(); hmVideoPreview.style.display = 'none'; }
        if (hmPhotoDropInner) hmPhotoDropInner.style.display = '';
        document.getElementById('hmFeelingChip').style.display = 'none';
        document.getElementById('hmFeelingEmoji').textContent = '';
        document.getElementById('hmFeelingLabel').textContent = '';
        if (document.getElementById('hmEventTitle')) document.getElementById('hmEventTitle').value = '';
        if (document.getElementById('hmEventDate')) document.getElementById('hmEventDate').value = '';
        if (document.getElementById('hmEventLocation')) document.getElementById('hmEventLocation').value = '';
        if (eventImageInput) eventImageInput.value = '';
        if (eventImagePreview) eventImagePreview.style.display = 'none';
        Object.values(panels).forEach(id => {
          const el = document.getElementById(id);
          if (el) el.style.display = 'none';
        });
        document.querySelectorAll('.hm-attach').forEach(button => button.classList.remove('active'));
        activePanel = null;
        hmSubmit.textContent = 'Post';
        updateHmSubmitState();
        window.lucide?.createIcons({ attrs: { 'stroke-width': 2.5, width: null, height: null } });
        closeHomePostModal();
        window.NacosPosts?.showToast?.('Post published!');
      } else if (data.video_limit) {
        const modal = document.getElementById('videoLimitModal');
        if (modal) modal.style.display = 'flex';
        hmSubmit.disabled = false;
        hmSubmit.textContent = 'Post';
      } else {
        showPostError(data.error || 'Could not create post. Please try again.', data.video_limit ? 'Video upload limit' : 'Could not publish post');
        hmSubmit.disabled = false;
        hmSubmit.textContent = 'Post';
      }
    } catch (e) {
      showPostError(e.message || 'Network error. Please try again.');
      hmSubmit.disabled = false;
      hmSubmit.textContent = 'Post';
    }
  };

  hmSubmit.addEventListener('click', submitHomePost);
}

async function loadPosts(skipInitial = false) {
  const container = document.getElementById('postsContainer');
  if (!container || !window.NacosPosts) return;

  const emptyOpts = {
    emptyIcon: 'sparkles',
    emptyTitle: 'No posts yet',
    emptyDesc: 'Be the first NACOSite to share a campus update, project highlight, or photo.',
    emptyActionLabel: 'Create first post',
    onEmptyAction: () => document.getElementById('homePrompt')?.click(),
  };

  const moreWrap = document.getElementById('homePostsMoreWrap');
  const moreButton = document.getElementById('homePostsMoreBtn');
  const pageSize = 30;
  if (!Array.isArray(window._homeLoadedPosts)) window._homeLoadedPosts = [];
  if (!skipInitial) {
    try {
      const raw = document.getElementById('homePostsData')?.textContent;
      if (raw) window._homeLoadedPosts = JSON.parse(raw);
      container.dataset.hasMore = container.dataset.hasMore || 'false';
      window.NacosPosts.mountFeed(container, window._homeLoadedPosts, emptyOpts);
    } catch (_) {}
  }

  const renderLoadedPosts = () => {
    window.NacosPosts.mountFeed(container, window._homeLoadedPosts, emptyOpts);
    if (moreWrap) moreWrap.hidden = container.dataset.hasMore !== 'true';
  };
  if (moreButton && !moreButton.dataset.bound) {
    moreButton.dataset.bound = 'true';
    moreButton.addEventListener('click', async () => {
      if (moreButton.disabled || !window.POST_LIST_URL) return;
      moreButton.disabled = true;
      moreButton.innerHTML = '<i data-lucide="loader-circle"></i> Loading…';
      try {
        const url = new URL(window.POST_LIST_URL, window.location.origin);
        url.searchParams.set('limit', String(pageSize));
        url.searchParams.set('offset', String(window._homeLoadedPosts.length));
        const response = await fetch(url, {
          cache: 'no-store',
          headers: { 'X-Requested-With': 'XMLHttpRequest', 'X-CSRFToken': window.CSRF_TOKEN || '' },
        });
        if (!response.ok) throw new Error(`Request failed (${response.status})`);
        const data = await response.json();
        const loadedIds = new Set(window._homeLoadedPosts.map(post => String(post.id)));
        window._homeLoadedPosts.push(...(data.posts || []).filter(post => !loadedIds.has(String(post.id))));
        container.dataset.hasMore = data.has_more ? 'true' : 'false';
        renderLoadedPosts();
      } catch (error) {
        console.warn('Could not load more posts', error);
        window.NacosPosts.showToast?.('Could not load more posts. Please try again.');
      } finally {
        moreButton.disabled = false;
        moreButton.innerHTML = '<i data-lucide="chevron-down"></i> See more posts';
        window.lucide?.createIcons({ attrs: { 'stroke-width': 2.5, width: null, height: null } });
      }
    });
  }

  /* Refresh the first page without discarding pages already loaded by the user. */
  if (!window.POST_LIST_URL) return;
  try {
    const url = new URL(window.POST_LIST_URL, window.location.origin);
    url.searchParams.set('limit', String(pageSize));
    url.searchParams.set('offset', '0');
    const res = await fetch(url, {
      cache: 'no-store',
      headers: { 'X-Requested-With': 'XMLHttpRequest', 'X-CSRFToken': window.CSRF_TOKEN || '' },
    });
    if (!res.ok) return;
    const data = await res.json();
    const searchVal = (document.querySelector('.search input')?.value || '').trim();
    if (!searchVal) {
      const firstPage = data.posts || [];
      const firstPageIds = new Set(firstPage.map(post => String(post.id)));
      const previouslyLoaded = window._homeLoadedPosts.filter(post => !firstPageIds.has(String(post.id)));
      window._homeLoadedPosts = [...firstPage, ...previouslyLoaded];
      container.dataset.hasMore = data.has_more ? 'true' : 'false';
      renderLoadedPosts();
    }
  } catch (e) {
    console.warn('Could not load posts', e);
  }
}

window._refreshHomeFeed = () => loadPosts(true);

function initializePage() {
  if (document.body.dataset.pageInit) return;
  document.body.dataset.pageInit = '1';

  initializeMobileHeader();
  initializeNavIcons();
  const searchInput = initializeSearch();
  initializeTheme();
  initializeSidebarActiveState();
  initializeSidebarToggle();
  initializeMoreMenu();
  initializeProfileMenu();
  initializeHomePostModal(searchInput);
  initializeHeroCarousel();
  loadPosts();
  const requestedPostId = new URL(location.href).searchParams.get('post');
  if (requestedPostId) {
    const revealPost = () => {
      const target = document.getElementById(`post-${requestedPostId}`);
      if (target) {
        target.scrollIntoView({ behavior: 'smooth', block: 'center' });
        target.classList.add('post-link-highlight');
        setTimeout(() => target.classList.remove('post-link-highlight'), 1800);
        return true;
      }
      return false;
    };
    setTimeout(revealPost, 500);
    setTimeout(revealPost, 1400);
    setTimeout(revealPost, 2600);
  }

  window.lucide?.createIcons({ attrs: { 'stroke-width': 2.5, width: null, height: null } });
}

document.addEventListener('DOMContentLoaded', initializePage);
window._initializePage = initializePage;
