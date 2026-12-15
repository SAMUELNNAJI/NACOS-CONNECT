const photoSet = [12, 45, 47, 11, 32, 5, 14, 25, 49, 16, 33, 52];
const navIcons = ['house', 'compass', 'message-circle', 'bell', 'users-round', 'users-round', 'calendar-days', 'store', 'bookmark', 'settings', 'circle-help', 'log-out'];
const navSections = ['home', 'explore', 'messages', 'notifications', 'friends', 'groups', 'events', 'marketplace', 'saved', 'settings', 'help', 'logout'];

const staticPosts = [
  {
    author: 'Amaka Nwosu', avatar: 44, department: 'Software Engineering', ago: '35m ago',
    content: 'Small steps every day become big wins. Just completed my first web portfolio!',
    tags: '#NACOSite #BuildInPublic #WebDevelopment', image: 'photo-1498050108023-c5249f4df085', likes: 128, comments: 18, shares: 6
  },
  {
    author: 'Ibrahim Musa', avatar: 15, department: 'Computer Science', ago: '1h ago',
    content: 'Code, coffee, and a little patience. That is the plan for this week. What are you building?',
    tags: '#NACOS #CodingLife #StudentDeveloper', image: 'photo-1519389950473-47ba0277781c', likes: 94, comments: 22, shares: 9
  },
  {
    author: 'Chisom Eze', avatar: 32, department: 'Cybersecurity', ago: '2h ago',
    content: 'Reminder: learn security the right way, practise in your own lab, and always protect people’s data.',
    tags: '#CyberSecurity #LearnResponsibly #NACOSite', image: 'photo-1550751827-4bd374c3f58b', likes: 203, comments: 31, shares: 17
  },
  {
    author: 'Tunde Akin', avatar: 13, department: 'Data Science', ago: '3h ago',
    content: 'Our study group is meeting at the library by 4pm. Bring your questions and let’s work through them together.',
    tags: '#StudyTogether #DataScience #CampusLife', image: 'photo-1521737711867-e3b97375f902', likes: 76, comments: 14, shares: 4
  },
  {
    author: 'Adaobi Okafor', avatar: 49, department: 'Computer Science', ago: '4h ago',
    content: 'The best part of tech is building things that make everyday life a bit easier. Keep creating!',
    tags: '#TechForGood #NACOSite #Innovation', image: 'photo-1516321318423-f06f85e504b3', likes: 167, comments: 26, shares: 12
  },
  {
    author: 'Emeka Chukwu', avatar: 60, department: 'Networking', ago: '5h ago',
    content: 'Lab session was a success. We finally got the network topology working end to end.',
    tags: '#Networking #HandsOnLearning #PolyLife', image: 'photo-1558494949-ef010cbdcc31', likes: 82, comments: 11, shares: 3
  },
  {
    author: 'Zainab Bello', avatar: 25, department: 'Information Technology', ago: '6h ago',
    content: 'Freshers, ask questions, find your people, and enjoy the journey. There is room for everyone here.',
    tags: '#Freshers #OneNACOSOneNaija #Community', image: 'photo-1529156069898-49953e39b3ac', likes: 241, comments: 42, shares: 28
  },
  {
    author: 'David Techie', avatar: 12, department: 'Computer Science', ago: '8h ago',
    content: 'A quick reminder to back up your projects before you start experimenting. Future you will be grateful.',
    tags: '#DeveloperTips #Git #NACOSite', image: 'photo-1515879218367-8466d910aaa4', likes: 119, comments: 16, shares: 21
  },
  {
    author: 'Precious Daniel', avatar: 45, department: 'Software Engineering', ago: '10h ago',
    content: 'Designing with accessibility in mind is not extra work. It is how we make the web better for everyone.',
    tags: '#Accessibility #Design #WebDevelopment', image: 'photo-1559028012-481c04fa702d', likes: 153, comments: 19, shares: 11
  },
  {
    author: 'Chinaza Okonkwo', avatar: 11, department: 'Computer Science', ago: '12h ago',
    content: 'Proud of everyone who showed up for the tech community meetup today. The ideas were brilliant!',
    tags: '#TechCommunity #NACOS #OneNACOSOneNaija', image: 'photo-1517248135467-4c7edcad34c4', likes: 187, comments: 27, shares: 15
  }
];

function makeElement(tag, className, text) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  if (text !== undefined) element.textContent = text;
  return element;
}

function createPostCard(post) {
  const article = makeElement('article', 'feed card');
  const header = makeElement('div', 'post-header');
  const avatar = makeElement('img', 'avatar');
  avatar.src = `https://i.pravatar.cc/100?img=${post.avatar}`;
  avatar.alt = `${post.author}'s profile`;

  const authorBlock = makeElement('div');
  const name = makeElement('h2', '', post.author);
  const badge = makeElement('span', '', ' ✓');
  name.append(badge);
  const meta = makeElement('small', '', `${post.ago} • ${post.department}`);
  authorBlock.append(name, meta);
  header.append(avatar, authorBlock, makeElement('strong', '', '•••'));

  const paragraph = makeElement('p', '', post.content);
  paragraph.append(document.createElement('br'));
  const tags = makeElement('a', '', post.tags);
  paragraph.append(tags);

  let image;
  if (post.image) {
    image = makeElement('img', 'post-image');
    image.src = `https://images.unsplash.com/${post.image}?auto=format&fit=crop&w=1200&q=85`;
    image.alt = `Photo shared by ${post.author}`;
    image.loading = 'lazy';
  }

  const engagement = makeElement('div', 'engagement');
  engagement.append(
    makeElement('span', '', `🔵 ❤️ 😮  ${post.likes}`),
    makeElement('span', '', `${post.comments} comments  ${post.shares} shares`)
  );

  const actions = makeElement('div', 'feed-actions');
  [
    ['thumbs-up', 'Like'],
    ['message-circle', 'Comment'],
    ['forward', 'Share'],
    ['bookmark', 'Save']
  ].forEach(([icon, label]) => {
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
  const toggle = document.querySelector('.theme-toggle');
  toggle.setAttribute('aria-label', isDark ? 'Switch to light mode' : 'Switch to dark mode');
  toggle.title = isDark ? 'Switch to light mode' : 'Switch to dark mode';
  const icon = makeElement('i');
  icon.dataset.lucide = isDark ? 'sun' : 'moon';
  toggle.replaceChildren(icon);
  window.lucide?.createIcons({ attrs: { 'stroke-width': 2.5 } });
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
  notice.hidden = !normalizedQuery || visibleCount > 0;
  notice.textContent = `No posts found for “${query.trim()}”. Try another name, topic, or hashtag.`;
}

function initializeHeroCarousel() {
  const hero = document.querySelector('.hero');
  const slides = [...hero.querySelectorAll('.hero-background')];
  const dots = [...hero.querySelectorAll('.hero-dot')];
  if (slides.length < 2 || slides.length !== dots.length) {
    console.error('The NACOS hero carousel needs matching slides and controls.');
    return;
  }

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

  const stopRotation = () => {
    window.clearInterval(timer);
    timer = undefined;
  };

  const startRotation = () => {
    stopRotation();
    const isEngaged = hero.matches(':hover') || hero.contains(document.activeElement);
    if (reducedMotion.matches || document.hidden || isEngaged) return;
    timer = window.setInterval(() => showSlide((activeIndex + 1) % slides.length), 6000);
  };

  dots.forEach((dot, index) => {
    dot.addEventListener('click', () => {
      showSlide(index);
      startRotation();
    });
  });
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

function initializePage() {
  initializeMobileHeader();

  document.querySelectorAll('.sidebar nav a').forEach((link, index) => {
    link.dataset.section = navSections[index];
    const icon = link.querySelector('i');
    icon.textContent = '';
    icon.dataset.lucide = navIcons[index];
  });

  const people = document.querySelector('.people');
  photoSet.forEach(number => {
    const person = makeElement('div', 'online-person');
    const avatar = makeElement('img');
    avatar.src = `https://i.pravatar.cc/80?img=${number}`;
    avatar.alt = 'Online NACOSite';
    const status = makeElement('i', 'online-status');
    person.append(avatar, status);
    people.append(person);
  });

  const main = document.querySelector('main');
  const firstPost = document.querySelector('.feed');
  let insertionPoint = firstPost.nextSibling;
  staticPosts.forEach(post => {
    const card = createPostCard(post);
    main.insertBefore(card, insertionPoint);
    insertionPoint = card.nextSibling;
  });

  const emptyNotice = makeElement('p', 'search-empty');
  emptyNotice.hidden = true;
  main.append(emptyNotice);

  const search = document.querySelector('.search');
  const searchInput = search.querySelector('input');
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

  const themeToggle = document.querySelector('.theme-toggle');
  themeToggle.addEventListener('click', () => {
    const currentTheme = document.documentElement.dataset.theme;
    setTheme(currentTheme === 'dark' ? 'light' : 'dark');
  });
  try {
    setTheme(localStorage.getItem('nacos-theme') || 'light');
  } catch (error) {
    console.warn('Could not restore the NACOS Connect theme preference.', error);
    setTheme('light');
  }

  document.querySelectorAll('.sidebar nav a').forEach(link => {
    link.addEventListener('click', () => {
      document.querySelector('.sidebar nav .active')?.classList.remove('active');
      link.classList.add('active');
    });
  });

  document.querySelector('.post').addEventListener('click', () => {
    const prompt = document.querySelector('.prompt');
    const content = prompt.value.trim();
    if (!content) {
      prompt.focus();
      return;
    }
    const newPost = createPostCard({
      author: 'Grace Uranta',
      avatar: 47,
      department: 'Computer Science',
      ago: 'Just now',
      content,
      tags: '#NACOSite #OneNACOSOneNaija',
      image: '',
      likes: 0,
      comments: 0,
      shares: 0
    });
    document.querySelector('main').insertBefore(newPost, document.querySelector('.feed'));
    prompt.value = '';
    filterPosts(searchInput.value);
    window.lucide?.createIcons({ attrs: { 'stroke-width': 2.5 } });
  });

  document.querySelector('.menu-toggle').addEventListener('click', () => {
    document.querySelector('.sidebar').classList.toggle('open');
  });
  const moreToggle = document.querySelector('.more-toggle');
  const moreMenu = document.querySelector('.more-menu');
  const setMoreMenuOpen = isOpen => {
    moreMenu.classList.toggle('open', isOpen);
    moreToggle.setAttribute('aria-expanded', String(isOpen));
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

  const profileMenu = document.querySelector('.profile-menu');
  document.querySelector('.profile-trigger').addEventListener('click', event => {
    event.stopPropagation();
    profileMenu.classList.toggle('open');
  });
  document.addEventListener('click', event => {
    if (!profileMenu.contains(event.target)) profileMenu.classList.remove('open');
  });

  initializeHeroCarousel();
  window.lucide?.createIcons({ attrs: { 'stroke-width': 2.5 } });
}

document.addEventListener('DOMContentLoaded', initializePage);
