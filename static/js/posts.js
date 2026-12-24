/* Shared feed post card renderer, interactive actions, Share modal, and live real-time sync */
(() => {
  function getCSRF() {
    const m = document.cookie.match(/(?:^|; )csrftoken=([^;]*)/);
    if (m) return decodeURIComponent(m[1]);
    return window.CSRF_TOKEN || document.querySelector('input[name="csrfmiddlewaretoken"]')?.value || '';
  }

  function esc(str) {
    return String(str ?? '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function refreshIcons() {
    window.lucide?.createIcons({ attrs: { 'stroke-width': 2.5, width: null, height: null } });
  }

  function textWithLines(str) {
    return esc(str).replace(/\r\n|\r|\n/g, '<br>');
  }

  async function apiPost(url, body = {}) {
    const res = await fetch(url, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-CSRFToken': getCSRF(),
        'X-Requested-With': 'XMLHttpRequest',
      },
      body: JSON.stringify(body),
    });
    try {
      const data = await res.json();
      if (!res.ok && !data.error) data.error = `Request failed (${res.status})`;
      return data;
    } catch (_) {
      return { ok: false, error: `Request failed (${res.status})` };
    }
  }

  function showToast(msg) {
    let toast = document.getElementById('nacosToast');
    if (!toast) {
      toast = document.createElement('div');
      toast.id = 'nacosToast';
      toast.className = 'nacos-toast';
      document.documentElement.appendChild(toast);
    }
    toast.textContent = msg;
    toast.classList.add('show');
    clearTimeout(toast._t);
    toast._t = setTimeout(() => toast.classList.remove('show'), 2400);
  }

  function updateNotifBadges(count) {
    const n = Math.max(0, parseInt(count, 10) || 0);
    document.querySelectorAll('.js-notif-badge').forEach(badge => {
      badge.textContent = String(n);
      badge.hidden = n === 0;
    });
  }

  function updateMsgBadges(count) {
    const n = Math.max(0, parseInt(count, 10) || 0);
    document.querySelectorAll('.js-msg-badge').forEach(badge => {
      badge.textContent = String(n);
      badge.hidden = n === 0;
    });
  }

  function updateFriendsBadges(count) {
    const n = Math.max(0, parseInt(count, 10) || 0);
    document.querySelectorAll('.js-friends-badge').forEach(badge => {
      badge.textContent = String(n);
      badge.hidden = n === 0;
    });
  }

  function updateSavedBadges(count) {
    const n = Math.max(0, parseInt(count, 10) || 0);
    document.querySelectorAll('.js-saved-badge').forEach(badge => {
      badge.textContent = String(n);
      badge.hidden = n === 0;
    });
  }

  async function syncUnreadBadge() {
    try {
      const res = await fetch('/notifications/unread-count/', {
        cache: 'no-store',
        headers: { 'X-Requested-With': 'XMLHttpRequest' },
      });
      if (!res.ok) return;
      const data = await res.json();
      if (typeof data.unread_count === 'number') updateNotifBadges(data.unread_count);
      if (typeof data.unread_messages_count === 'number') updateMsgBadges(data.unread_messages_count);
      if (typeof data.pending_friends_count === 'number') updateFriendsBadges(data.pending_friends_count);
      if (typeof data.saved_posts_count === 'number') updateSavedBadges(data.saved_posts_count);
      if (typeof data.online_friends_count === 'number') {
        const cntEl = document.getElementById('onlineFriendsCount');
        if (cntEl) cntEl.textContent = String(data.online_friends_count);
      }
      if (Array.isArray(data.online_friends)) {
        const onlineById = new Map(data.online_friends.map(friend => [Number(friend.id), friend.is_online]));
        document.querySelectorAll('.msg-online-dot[data-friend-id]').forEach(dot => {
          const isOnline = onlineById.get(Number(dot.dataset.friendId));
          if (typeof isOnline === 'boolean') dot.style.display = isOnline ? '' : 'none';
        });
        const peopleEl = document.getElementById('onlineFriendsPeople');
        if (peopleEl) {
          if (data.online_friends.length) {
            peopleEl.innerHTML = data.online_friends.slice(0, 12).map(f => `
                <a class="online-person-link" href="${esc(f.chat_url || ('/chat/' + f.id + '/'))}" title="Chat with ${esc(f.full_name)}">
                  ${f.avatar_url ? `<img src="${esc(f.avatar_url)}" alt="${esc(f.full_name)}">` : `<span class="online-person-ph profile-icon" aria-label="${esc(f.full_name)}"><i data-lucide="user-round"></i></span>`}
                  ${f.is_online ? '<i class="online-dot"></i>' : ''}
                </a>`).join('');
            window.lucide?.createIcons({ attrs: { 'stroke-width': 2.2, width: null, height: null } });
          } else if (!peopleEl.querySelector('.online-empty-state')) {
            peopleEl.innerHTML = `
              <div class="online-empty-state">
                <div class="online-empty-badge">
                  <div class="online-empty-icon"><i data-lucide="users-round"></i></div>
                  <span class="online-empty-pulse" aria-hidden="true"></span>
                </div>
                <p class="online-empty-title">No friends online yet</p>
                <p class="online-empty-sub">Connect with fellow NACOSites to see who’s active and start chatting.</p>
                <a class="online-empty-cta" href="/friends/" data-ajax>
                  <i data-lucide="user-plus"></i>
                  <span>Find Friends</span>
                </a>
              </div>`;
            window.lucide?.createIcons({ attrs: { 'stroke-width': 2.2, width: null, height: null } });
          }
        }
        const modalList = document.getElementById('onlineFriendsModalList');
        if (modalList) {
          modalList.innerHTML = data.online_friends.length
            ? data.online_friends.map(f => `
                <a class="online-modal-row" href="${esc(f.chat_url || ('/chat/' + f.id + '/'))}">
                  ${f.avatar_url ? `<img src="${esc(f.avatar_url)}" alt="${esc(f.full_name)}">` : `<span class="online-person-ph profile-icon" aria-label="${esc(f.full_name)}"><i data-lucide="user-round"></i></span>`}
                  <div style="flex:1;min-width:0">
                    <strong>${esc(f.full_name)}</strong>
                    <small>${f.is_online ? '● Online now' : esc(f.department)}</small>
                  </div>
                  <span class="online-chat-pill">Chat</span>
                </a>`).join('')
            : `<div class="online-empty-state" style="margin:6px 0">
                <div class="online-empty-badge">
                  <div class="online-empty-icon"><i data-lucide="users-round"></i></div>
                  <span class="online-empty-pulse" aria-hidden="true"></span>
                </div>
                <p class="online-empty-title">No friends added yet</p>
                <p class="online-empty-sub">Find classmates and friends to see their online status and message them.</p>
                <a class="online-empty-cta" href="/friends/" data-ajax>
                  <i data-lucide="user-plus"></i>
                  <span>Find Friends</span>
                </a>
              </div>`;
          window.lucide?.createIcons({ attrs: { 'stroke-width': 2.2, width: null, height: null } });
        }
      }
    } catch (_) {}
  }

  function renderAvatar(url, name, cls = 'avatar') {
    if (url) {
      return `<img class="${cls}" src="${esc(url)}" alt="${esc(name)}" onerror="this.style.display='none'">`;
    }
    return `<span class="${cls} profile-icon" aria-label="${esc(name)}"><i data-lucide="user-round"></i></span>`;
  }

  function renderCommentItem(c) {
    const avatarHtml = c.author_avatar
      ? `<img class="feed-comment-avatar" src="${esc(c.author_avatar)}" alt="${esc(c.author)}">`
      : `<span class="feed-comment-avatar profile-icon"><i data-lucide="user-round"></i></span>`;
    const authorUrl = c.author_username ? `/profile/${encodeURIComponent(c.author_username)}/` : '#';
    const isReply = Boolean(c.parent_id);
    const likesCount = c.likes_count || 0;
    const replyBadge = isReply && c.parent_author ? `<span style="color:#087832;font-weight:800;margin-right:4px">@${esc(c.parent_author)}</span>` : '';
    return `
      <div class="feed-comment-item ${isReply ? 'is-reply' : ''}" data-comment-id="${c.id}">
        <a href="${esc(authorUrl)}" style="text-decoration:none;flex-shrink:0">${avatarHtml}</a>
        <div class="feed-comment-main">
          <div class="feed-comment-bubble">
            <a class="feed-comment-author" href="${esc(authorUrl)}">${esc(c.author)}</a>
            <p>${replyBadge}${esc(c.content)}</p>
            ${c.voice_url ? `<audio controls preload="metadata" src="${esc(c.voice_url)}"></audio>` : ''}
          </div>
          <div class="feed-comment-meta">
            <span>${esc(c.created_at)}</span>
            <button type="button" class="js-comment-like ${c.is_liked ? 'liked' : ''}" data-comment-id="${c.id}">${c.is_liked ? 'Liked' : 'Like'}</button>
            <button type="button" class="js-comment-reply" data-comment-id="${c.id}" data-author="${esc(c.author)}">Reply</button>
            <span class="feed-comment-like-pill js-comment-like-count" ${likesCount ? '' : 'hidden'}>👍 ${likesCount}</span>
          </div>
        </div>
      </div>`;
  }

  function renderEmptyState(opts = {}) {
    const card = document.createElement('section');
    card.className = 'empty-feed-card card';
    const icon = opts.emptyIcon || 'sparkles';
    const title = opts.emptyTitle || 'No posts yet';
    const desc = opts.emptyDesc || 'Share an update, photo, or campus announcement to kick off the conversation.';
    const btnLabel = opts.emptyActionLabel || '';
    const btnHref = opts.emptyActionHref || '';

    card.innerHTML = `
      <div class="empty-feed-icon"><i data-lucide="${esc(icon)}"></i></div>
      <h3>${esc(title)}</h3>
      <p>${esc(desc)}</p>
      ${btnLabel ? (
        btnHref
          ? `<a class="empty-feed-cta" href="${esc(btnHref)}"><i data-lucide="arrow-right"></i> ${esc(btnLabel)}</a>`
          : `<button type="button" class="empty-feed-cta js-empty-cta"><i data-lucide="plus"></i> ${esc(btnLabel)}</button>`
      ) : ''}`;

    if (typeof opts.onEmptyAction === 'function') {
      card.querySelector('.js-empty-cta')?.addEventListener('click', opts.onEmptyAction);
    }
    return card;
  }

  function renderSharedEmbed(sp) {
    if (!sp) return '';
    const spUrl = sp.author_url || (sp.author_username ? `/profile/${encodeURIComponent(sp.author_username)}/` : '#');
    const sharedContent = String(sp.content || '');
    const sharedBodyId = `shared-post-body-${sp.id}`;
    const sharedBodyIsLong = sharedContent.length > 300;
    const mediaHtml = sp.image_url
      ? (sp.post_type === 'video'
        ? `<video class="shared-post-embed-img post-image" src="${esc(sp.image_url)}" controls playsinline preload="metadata"></video>`
        : `<img class="shared-post-embed-img" src="${esc(sp.image_url)}" alt="Shared photo" loading="lazy">`)
      : '';
    return `
      <div class="shared-post-embed">
        <div class="shared-post-embed-head">
          ${renderAvatar(sp.avatar_url, sp.author, 'avatar')}
          <div>
            <strong><a href="${esc(spUrl)}">${esc(sp.author)}</a></strong>
            <small>${esc(sp.created_at)} • ${esc(sp.department || 'NACOSite')}</small>
          </div>
        </div>
        ${sharedContent ? `<div class="feed-body-container${sharedBodyIsLong ? ' is-collapsed' : ''}"><p class="shared-post-embed-body feed-body-text" id="${esc(sharedBodyId)}">${textWithLines(sharedContent)}</p>${sharedBodyIsLong ? `<button type="button" class="feed-text-toggle js-post-text-toggle" aria-expanded="false" aria-controls="${esc(sharedBodyId)}">See more</button>` : ''}</div>` : ''}
        ${sp.event_text ? `<p class="shared-post-embed-body" style="color:#087832;font-weight:800">${esc(sp.event_text)}</p>` : ''}
        ${mediaHtml}
      </div>`;
  }

  function createPostCard(post) {
    const article = document.createElement('article');
    article.className = 'feed card';
    article.dataset.postId = post.id;
    article.id = `post-${post.id}`;

    const likes = post.likes || 0;
    const commentsCount = post.comments_count ?? (Array.isArray(post.comments) ? post.comments.length : (post.comments || 0));
    const sharesCount = post.shares || 0;
    const commentsList = Array.isArray(post.comments) ? post.comments : [];
    const authorUrl = post.author_url || (post.author_username ? `/profile/${encodeURIComponent(post.author_username)}/` : '#');

    const feelingHtml = post.feeling
      ? `<span class="feed-feeling-line">${esc(post.author)} is feeling ${esc(post.feeling)}</span>`
      : '';
    const eventHtml = post.event_text
      ? `<span class="feed-event-pill">${esc(post.event_text)}</span>`
      : '';

    const hasMainParagraph = Boolean(post.content || feelingHtml || eventHtml);
    const group = post.group;
    const groupContext = group ? `
      <div class="feed-group-context">
        ${group.cover_url ? `<img src="${esc(group.cover_url)}" alt="" class="feed-group-context-cover">` : '<span class="feed-group-context-icon"><i data-lucide="users"></i></span>'}
        <div class="feed-group-context-copy">
          <small>Posted in</small>
          <a href="${esc(group.url)}">${esc(group.name)}</a>
        </div>
        ${group.is_joined
          ? `<a class="feed-group-context-action is-joined" href="${esc(group.url)}">Joined</a>`
          : `<button type="button" class="feed-group-context-action js-group-feed-join" data-group-id="${esc(group.id)}" data-group-url="${esc(group.join_url)}">Join group</button>`}
      </div>` : '';

    const postContent = String(post.content || '');
    const hasLongContent = postContent.length > 300;
    const bodyId = `feed-body-${post.id}`;

    article.innerHTML = `
      ${groupContext}
      <div class="post-header">
        <a href="${esc(authorUrl)}" class="post-author-link">${renderAvatar(post.avatar_url, post.author, 'avatar')}</a>
        <div class="post-author-meta">
          <h2>
            <a href="${esc(authorUrl)}">${esc(post.author)}</a>
            <span class="verified" title="Verified NACOSite"><i data-lucide="badge-check"></i></span>
          </h2>
          <small>${esc(post.created_at)} • ${esc(post.department || 'NACOSite')}</small>
        </div>
        <div class="post-more-wrap">
          <button type="button" class="post-more-trigger" aria-label="Post options">•••</button>
          <div class="post-more-menu">
            <button type="button" class="js-copy-link"><i data-lucide="link"></i> Copy link</button>
            <button type="button" class="js-share-story"><i data-lucide="circle-play"></i> Share to story</button>
            <a href="${esc(authorUrl)}"><i data-lucide="user-round"></i> View profile</a>
            ${post.can_edit ? `
              <button type="button" class="js-edit-post"><i data-lucide="pencil"></i> Edit post</button>
              <button type="button" class="danger js-delete-post"><i data-lucide="trash-2"></i> Delete post</button>
            ` : ''}
          </div>
        </div>
      </div>
      ${hasMainParagraph ? `<div class="feed-body-container${hasLongContent ? ' is-collapsed' : ''}"><p class="feed-body-text" id="${esc(bodyId)}">${textWithLines(postContent)}${feelingHtml}${eventHtml}</p>${hasLongContent ? `<button type="button" class="feed-text-toggle js-post-text-toggle" aria-expanded="false" aria-controls="${esc(bodyId)}">See more</button>` : ''}</div>` : ''}
      ${renderSharedEmbed(post.shared_post)}
      ${post.image_url
        ? (post.post_type === 'video'
          ? `<video class="post-image" src="${esc(post.image_url)}" controls playsinline preload="metadata" aria-label="Video shared by ${esc(post.author)}"></video>`
          : `<img class="post-image" src="${esc(post.image_url)}" alt="Photo shared by ${esc(post.author)}" loading="lazy">`)
        : ''}
      <div class="engagement">
        <button type="button" class="js-likes-count js-reactions-summary"><i data-lucide="smile"></i> ${likes} reaction${likes === 1 ? '' : 's'}</button>
        <span class="js-stats-count">${commentsCount} comment${commentsCount === 1 ? '' : 's'} &nbsp; ${sharesCount} share${sharesCount === 1 ? '' : 's'}</span>
      </div>
      <div class="feed-actions">
        <button type="button" class="js-like-btn ${post.is_liked ? 'is-liked' : ''}" data-action="like" data-post-id="${post.id}">
          <i data-lucide="thumbs-up"></i><span>${post.viewer_reaction ? ({like:'Liked',love:'Loved',haha:'Haha',wow:'Wow',sad:'Sad',angry:'Angry'}[post.viewer_reaction] || 'Liked') : (post.is_liked ? 'Liked' : 'Like')}</span>
        </button>
        <button type="button" class="js-comment-btn" data-action="comment" data-post-id="${post.id}">
          <i data-lucide="message-circle"></i><span>Comment</span>
        </button>
        <button type="button" class="js-share-btn" data-action="share" data-post-id="${post.id}">
          <i data-lucide="forward"></i><span>Share</span>
        </button>
        <button type="button" class="js-save-btn ${post.is_saved ? 'is-saved' : ''}" data-action="save" data-post-id="${post.id}">
          <i data-lucide="${post.is_saved ? 'bookmark-check' : 'bookmark'}"></i><span>${post.is_saved ? 'Saved' : 'Save'}</span>
        </button>
        <button type="button" class="js-more-action" aria-label="More actions"><i data-lucide="ellipsis"></i></button>
      </div>
      <div class="feed-comments">
        <div class="feed-comment-list">${commentsList.map(renderCommentItem).join('')}</div>
        <div class="feed-comment-reply-bar">
          <span>Replying to <strong class="js-reply-target"></strong></span>
          <button type="button" class="js-cancel-reply" aria-label="Cancel reply">✕</button>
        </div>
        <form class="feed-comment-form">
          ${renderAvatar(window.CURRENT_USER_AVATAR || '', window.CURRENT_USER_NAME || 'You', 'feed-comment-me')}
          <div class="feed-comment-input-wrap">
            <input type="text" placeholder="Write a comment…" maxlength="1000">
            <button type="button" class="js-comment-voice" aria-label="Record voice comment" title="Record up to 2 minutes"><i data-lucide="mic"></i></button>
            <button type="submit" aria-label="Post comment"><i data-lucide="send"></i></button>
          </div>
        </form>
      </div>`;

    article._postData = post;
    return article;
  }

  function stopOtherVideos(activeVideo) {
    document.querySelectorAll('video.post-image').forEach(video => {
      if (video !== activeVideo && !video.paused) video.pause();
    });
  }

  document.addEventListener('play', event => {
    if (event.target instanceof HTMLVideoElement && event.target.matches('video.post-image')) {
      stopOtherVideos(event.target);
    }
  }, true);

  /* ─── Global Share Modal ───────────────────────────────────────────── */
  let shareCtx = null;

  function ensureShareModal() {
    let modal = document.getElementById('nacosShareModal');
    if (modal) {
      if (!modal.querySelector('#nacosShareStoryBtn')) {
        const submit = modal.querySelector('#nacosShareNowBtn');
        if (submit) {
          let actions = submit.closest('.nacos-share-primary-actions');
          if (!actions) {
            actions = document.createElement('div');
            actions.className = 'nacos-share-primary-actions';
            submit.before(actions);
            actions.append(submit);
          }
          const storyButton = document.createElement('button');
          storyButton.type = 'button';
          storyButton.id = 'nacosShareStoryBtn';
          storyButton.className = 'nacos-share-story';
          storyButton.innerHTML = '<i data-lucide="circle-play"></i> Share to Story';
          actions.append(storyButton);
          storyButton.addEventListener('click', async () => {
            if (!shareCtx) return;
            storyButton.disabled = true;
            try {
              const res = await apiPost(`/posts/${shareCtx.postId}/story/`);
              if (res.ok) {
                modal.style.display = 'none';
                document.body.style.overflow = '';
                shareCtx = null;
                showToast('Shared to your story.');
              } else {
                showToast(res.error || 'Could not share to story.');
              }
            } catch (_) {
              showToast('Network error while sharing to story.');
            } finally {
              storyButton.disabled = false;
            }
          });
          refreshIcons();
        }
      }
      return modal;
    }

    modal = document.createElement('div');
    modal.id = 'nacosShareModal';
    modal.className = 'nacos-share-backdrop';
    modal.setAttribute('role', 'dialog');
    modal.setAttribute('aria-modal', 'true');
    modal.innerHTML = `
      <div class="nacos-share-card">
        <div class="nacos-share-head">
          <h3>Share post</h3>
          <button type="button" class="nacos-share-close" id="nacosShareClose" aria-label="Close"><i data-lucide="x"></i></button>
        </div>
        <div class="nacos-share-body">
          <div class="nacos-share-me">
            ${renderAvatar(window.CURRENT_USER_AVATAR || '', window.CURRENT_USER_NAME || 'You', 'avatar')}
            <div class="nacos-share-me-info">
              <strong>${esc(window.CURRENT_USER_NAME || 'You')}</strong>
              <select id="nacosShareAudience" aria-label="Share audience">
                <option value="public">🌐 Public</option>
                <option value="friends">👥 Friends</option>
              </select>
            </div>
            <button type="button" class="nacos-share-copy-pill" id="nacosShareCopyBtn" title="Copy post link"><i data-lucide="link"></i> Copy link</button>
          </div>
          <textarea id="nacosShareCaption" placeholder="Say something about this post…"></textarea>
          <div class="nacos-share-preview" id="nacosSharePreview"></div>
          <div class="nacos-share-primary-actions">
            <button type="button" class="nacos-share-submit" id="nacosShareNowBtn"><i data-lucide="send"></i> Share to Feed</button>
            <button type="button" class="nacos-share-story" id="nacosShareStoryBtn"><i data-lucide="circle-play"></i> Share to Story</button>
          </div>
          <div class="nacos-share-chat-box">
            <div class="nacos-share-chat-head">
              <p class="nacos-share-label">Send in Messenger</p>
              <span>Quick send to friends</span>
            </div>
            <div class="nacos-share-friends" id="nacosShareFriends">
              <small style="color:#637168;font-weight:700">Loading friends…</small>
            </div>
          </div>
        </div>
      </div>`;

    document.documentElement.appendChild(modal);

    const close = () => {
      modal.style.display = 'none';
      document.body.style.overflow = '';
      shareCtx = null;
    };

    modal.querySelector('#nacosShareClose').addEventListener('click', close);
    modal.addEventListener('click', e => { if (e.target === modal) close(); });
    document.addEventListener('keydown', e => {
      if (e.key === 'Escape' && modal.style.display === 'flex') close();
    });

    const updateCardShareCount = (shares) => {
      if (!shareCtx) return;
      const { card, post } = shareCtx;
      post.shares = shares;
      const cCount = post.comments_count ?? (post.comments?.length || 0);
      const stats = card.querySelector('.js-stats-count');
      if (stats) {
        stats.innerHTML = `${cCount} comment${cCount === 1 ? '' : 's'} &nbsp; ${shares} share${shares === 1 ? '' : 's'}`;
      }
    };

    modal.querySelector('#nacosShareNowBtn').addEventListener('click', async () => {
      if (!shareCtx) return;
      const btn = modal.querySelector('#nacosShareNowBtn');
      const caption = modal.querySelector('#nacosShareCaption').value.trim();
      const audience = modal.querySelector('#nacosShareAudience').value;
      const postId = shareCtx.postId;
      btn.disabled = true;
      btn.textContent = 'Sharing…';
      try {
        const res = await apiPost(`/posts/${postId}/share/`, { mode: 'repost', caption, audience });
        if (res.ok) {
          updateCardShareCount(res.shares);
          if (res.repost) {
            const container = shareCtx.container;
            if (container && (container.id === 'postsContainer' || container.id === 'expPostsFeed')) {
              container.querySelector('.empty-feed-card')?.remove();
              const newCard = createPostCard(res.repost);
              const firstFeed = container.querySelector('.feed.card');
              if (firstFeed) container.insertBefore(newCard, firstFeed);
              else container.appendChild(newCard);
              refreshIcons();
            }
            if (typeof shareCtx.opts?.onRepost === 'function') {
              shareCtx.opts.onRepost(res.repost);
            }
          }
          close();
          showToast('Shared to your feed!');
        } else {
          showToast(res.error || 'Could not share post.');
        }
      } catch (_) {
        showToast('Network error while sharing.');
      } finally {
        btn.disabled = false;
        btn.innerHTML = '<i data-lucide="forward"></i> Share to Feed';
        refreshIcons();
      }
    });

    modal.querySelector('#nacosShareCopyBtn').addEventListener('click', async () => {
      if (!shareCtx) return;
      const postId = shareCtx.postId;
      const url = `${location.origin}/share/posts/${postId}/`;
      try { await navigator.clipboard.writeText(url); } catch (_) {}
      try {
        const res = await apiPost(`/posts/${postId}/share/`, { mode: 'copy' });
        if (res.ok) updateCardShareCount(res.shares);
      } catch (_) {}
      close();
      showToast('Post link copied!');
    });

    modal.querySelector('#nacosShareStoryBtn').addEventListener('click', async () => {
      if (!shareCtx) return;
      const btn = modal.querySelector('#nacosShareStoryBtn');
      btn.disabled = true;
      try {
        const res = await apiPost(`/posts/${shareCtx.postId}/story/`);
        if (res.ok) {
          close();
          showToast('Shared to your story.');
        } else {
          showToast(res.error || 'Could not share to story.');
        }
      } catch (_) {
        showToast('Network error while sharing to story.');
      } finally {
        btn.disabled = false;
      }
    });

    return modal;
  }

  async function openShareModal(postId, post, card, container, opts) {
    const modal = ensureShareModal();
    shareCtx = { postId, post, card, container, opts };
    modal.querySelector('#nacosShareCaption').value = '';
    const previewEl = modal.querySelector('#nacosSharePreview');
    if (previewEl) {
      const target = post.shared_post || post;
      previewEl.innerHTML = `
        ${target.image_url ? `<img class="nacos-share-preview-img" src="${esc(target.image_url)}" alt="">` : ''}
        <div class="nacos-share-preview-meta">
          <strong>${esc(target.author || 'NACOSite')}</strong>
          <p>${esc(target.content || target.event_text || 'Photo post')}</p>
        </div>`;
    }
    modal.style.display = 'flex';
    document.body.style.overflow = 'hidden';
    refreshIcons();

    const listEl = modal.querySelector('#nacosShareFriends');
    listEl.innerHTML = '<small style="color:#637168;font-weight:700">Loading friends…</small>';
    try {
      const r = await fetch('/friends/json/', { cache: 'no-store', headers: { 'X-Requested-With': 'XMLHttpRequest' } });
      const data = await r.json();
      const friends = data.friends || [];
      if (!friends.length) {
        listEl.innerHTML = '<small style="color:#637168;font-weight:700">Add friends to send posts directly in chat.</small>';
        return;
      }
      listEl.innerHTML = '';
      friends.forEach(f => {
        const row = document.createElement('div');
        row.className = 'nacos-share-friend';
        row.innerHTML = `
          ${renderAvatar(f.avatar_url, f.full_name, 'avatar')}
          <span>${esc(f.full_name)}</span>
          <button type="button" class="nacos-share-send">Send</button>`;
        row.querySelector('.nacos-share-send').addEventListener('click', async function() {
          this.disabled = true;
          this.textContent = 'Sending…';
          try {
            const caption = modal.querySelector('#nacosShareCaption').value.trim();
            const res = await apiPost(`/posts/${postId}/share/`, { mode: 'message', recipient_id: f.id, caption });
            if (res.ok) {
              this.textContent = 'Sent!';
              const cCount = post.comments_count ?? (post.comments?.length || 0);
              post.shares = res.shares;
              const stats = card.querySelector('.js-stats-count');
              if (stats) {
                stats.innerHTML = `${cCount} comment${cCount === 1 ? '' : 's'} &nbsp; ${res.shares} share${res.shares === 1 ? '' : 's'}`;
              }
              showToast(`Sent to ${res.recipient_name || f.full_name}!`);
            } else {
              this.disabled = false;
              this.textContent = 'Send';
              showToast(res.error || 'Could not send.');
            }
          } catch (_) {
            this.disabled = false;
            this.textContent = 'Send';
          }
        });
        listEl.appendChild(row);
      });
      refreshIcons();
    } catch (_) {
      listEl.innerHTML = '<small style="color:#637168;font-weight:700">Could not load friends.</small>';
    }
  }

  function openImageLightbox(src) {
    if (!src) return;
    let lb = document.getElementById('nacosPostLightbox');
    if (!lb) {
      lb = document.createElement('div');
      lb.id = 'nacosPostLightbox';
      lb.style.cssText = 'display:none;position:fixed;inset:0;z-index:650;background:rgba(0,0,0,.92);align-items:center;justify-content:center;padding:20px';
      lb.innerHTML = '<button type="button" aria-label="Close" style="position:absolute;top:16px;right:16px;width:40px;height:40px;border:0;border-radius:50%;background:rgba(255,255,255,.18);color:#fff;font-size:20px;cursor:pointer;display:grid;place-items:center">✕</button><img src="" alt="" style="max-width:94vw;max-height:88vh;border-radius:12px;object-fit:contain">';
      const close = () => { lb.style.display = 'none'; document.body.style.overflow = ''; };
      lb.querySelector('button').addEventListener('click', close);
      lb.addEventListener('click', e => { if (e.target === lb) close(); });
      document.addEventListener('keydown', e => { if (e.key === 'Escape' && lb.style.display === 'flex') close(); });
      document.documentElement.appendChild(lb);
    }
    lb.querySelector('img').src = src;
    lb.style.display = 'flex';
    document.body.style.overflow = 'hidden';
  }

  function bindContainer(container, opts = {}) {
    if (!container) return;
    container._mountOpts = opts;
    if (container.dataset.postsBound === '1') return;
    container.dataset.postsBound = '1';

    container.addEventListener('click', async e => {
      const card = e.target.closest('.feed.card');
      if (!card) return;
      const textToggle = e.target.closest('.js-post-text-toggle');
      if (textToggle) {
        const body = textToggle.closest('.feed-body-container');
        const expanded = textToggle.getAttribute('aria-expanded') === 'true';
        body?.classList.toggle('is-collapsed', expanded);
        textToggle.setAttribute('aria-expanded', String(!expanded));
        textToggle.textContent = expanded ? 'See more' : 'See less';
        return;
      }
      const groupJoinBtn = e.target.closest('.js-group-feed-join');
      if (groupJoinBtn) {
        e.preventDefault();
        groupJoinBtn.disabled = true;
        try {
          const res = await apiPost(groupJoinBtn.dataset.groupUrl, {});
          if (res.ok) {
            const joined = Boolean(res.joined);
            card._postData.group.is_joined = joined;
            groupJoinBtn.className = joined
              ? 'feed-group-context-action is-joined'
              : 'feed-group-context-action js-group-feed-join';
            groupJoinBtn.textContent = joined ? 'Joined' : 'Join group';
            if (joined) {
              const url = card._postData.group.url;
              const link = document.createElement('a');
              link.className = 'feed-group-context-action is-joined';
              link.href = url;
              link.textContent = 'Joined';
              groupJoinBtn.replaceWith(link);
            } else {
              groupJoinBtn.disabled = false;
            }
            showToast(joined ? 'Joined group.' : 'Left group.');
            refreshIcons();
          } else {
            showToast(res.error || 'Could not update group membership.');
            groupJoinBtn.disabled = false;
          }
        } catch (_) {
          showToast('Network error while updating group membership.');
          groupJoinBtn.disabled = false;
        }
        return;
      }
      const voiceBtn = e.target.closest('.js-comment-voice');
      if (voiceBtn) {
        const form = voiceBtn.closest('.feed-comment-form');
        if (form._commentRecorder?.state === 'recording') {
          form._commentRecorder.stop();
          return;
        }
        if (!navigator.mediaDevices?.getUserMedia || typeof MediaRecorder === 'undefined') {
          showToast('Voice comments are not supported in this browser.');
          return;
        }
        try {
          const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
          const preferredMime = ['audio/webm;codecs=opus','audio/mp4','audio/ogg;codecs=opus'].find(type => MediaRecorder.isTypeSupported?.(type));
          const recorder = preferredMime ? new MediaRecorder(stream, { mimeType: preferredMime }) : new MediaRecorder(stream);
          const chunks = [];
          recorder.ondataavailable = ev => { if (ev.data.size) chunks.push(ev.data); };
          recorder.onstop = () => {
            stream.getTracks().forEach(track => track.stop());
            const mimeType = recorder.mimeType || 'audio/webm';
            const blob = new Blob(chunks, { type: mimeType });
            if (!blob.size) {
              showToast('No audio was captured. Please try again.');
            } else {
              form._voiceBlob = blob;
              form._voiceExtension = mimeType.includes('ogg') ? 'ogg' : mimeType.includes('mp4') ? 'm4a' : 'webm';
            }
            form._commentRecorder = null;
            clearTimeout(form._commentTimer);
            voiceBtn.classList.remove('recording');
            voiceBtn.style.color = '#087832';
            showToast('Voice note ready (max 2 minutes).');
          };
          form._commentRecorder = recorder;
          form._commentStream = stream;
          recorder.start();
          voiceBtn.classList.add('recording');
          form._commentTimer = setTimeout(() => { if (recorder.state === 'recording') recorder.stop(); }, 120000);
          showToast('Recording… tap the microphone again to stop.');
        } catch (_) {
          showToast('Microphone permission is required.');
        }
        return;
      }
      const postId = card.dataset.postId;
      const post = card._postData || {};
      const currentOpts = container._mountOpts || {};

      /* Post options menu */
      const moreTrigger = e.target.closest('.post-more-trigger, .js-more-action');
      if (moreTrigger) {
        e.stopPropagation();
        const menu = card.querySelector('.post-more-menu');
        document.querySelectorAll('.post-more-menu.open').forEach(m => { if (m !== menu) m.classList.remove('open'); });
        menu?.classList.toggle('open');
        return;
      }

      if (e.target.closest('.js-copy-link')) {
        const url = `${location.origin}/share/posts/${postId}/`;
        try { await navigator.clipboard.writeText(url); } catch (_) {}
        card.querySelector('.post-more-menu')?.classList.remove('open');
        showToast('Post link copied!');
        return;
      }

      if (e.target.closest('.js-share-story')) {
        card.querySelector('.post-more-menu')?.classList.remove('open');
        const res = await apiPost(`/posts/${postId}/story/`);
        if (res.ok) {
          if (typeof window.refreshStoryBar === 'function') {
            await window.refreshStoryBar();
          }
          showToast('Post shared to your story.');
        } else {
          showToast(res.error || 'Could not share post.');
        }
        return;
      }

      if (e.target.closest('.js-edit-post')) {
        card.querySelector('.post-more-menu')?.classList.remove('open');
        if (typeof currentOpts.onEdit === 'function') {
          currentOpts.onEdit(post, card);
        } else {
          openGlobalEditModal(post, card);
        }
        return;
      }

      if (e.target.closest('.js-delete-post')) {
        card.querySelector('.post-more-menu')?.classList.remove('open');
        if (!confirm('Delete this post?')) return;
        const res = await apiPost(`/posts/${postId}/delete/`);
        if (res.ok) {
          card.remove();
          if (typeof currentOpts.onDelete === 'function') currentOpts.onDelete(postId);
          if (!container.querySelector('.feed.card')) {
            container.appendChild(renderEmptyState(currentOpts));
            refreshIcons();
          }
          showToast('Post deleted.');
        } else {
          showToast(res.error || 'Could not delete post.');
        }
        return;
      }

      /* Like */
      const likeBtn = e.target.closest('.js-like-btn');
      if (likeBtn && postId) {
        likeBtn.disabled = true;
        try {
          const res = await apiPost(`/posts/${postId}/like/`);
          if (res.ok) {
            post.is_liked = res.liked;
            post.likes = res.likes;
            likeBtn.classList.toggle('is-liked', res.liked);
            const span = likeBtn.querySelector('span');
            if (span) span.textContent = res.liked ? 'Liked' : 'Like';
            const eng = card.querySelector('.js-likes-count');
            if (eng) {
              eng.innerHTML = `<i data-lucide="smile"></i> ${res.likes} reaction${res.likes === 1 ? '' : 's'}`;
              refreshIcons();
            }
          }
        } finally {
          likeBtn.disabled = false;
        }
        return;
      }

      const reactionsSummary = e.target.closest('.js-reactions-summary');
      if (reactionsSummary && postId) {
        const reactions = post.reactions || [];
        const icons = {like:'👍',love:'❤️',haha:'😂',wow:'😮',sad:'😢',angry:'😠'};
        let modal = document.getElementById('nacosReactionsModal');
        if (!modal) {
          modal = document.createElement('div');
          modal.id = 'nacosReactionsModal';
          modal.className = 'nacos-reactions-modal';
          modal.innerHTML = '<div class="nacos-reactions-card"><div class="nacos-reactions-head"><h3>Reactions</h3><button type="button" aria-label="Close">×</button></div><div class="nacos-reactions-list"></div></div>';
          document.documentElement.appendChild(modal);
          modal.querySelector('button').addEventListener('click', () => modal.classList.remove('open'));
          modal.addEventListener('click', ev => { if (ev.target === modal) modal.classList.remove('open'); });
        }
        modal.querySelector('.nacos-reactions-list').innerHTML = reactions.length
          ? reactions.map(r => `<div class="nacos-reaction-person"><span>${icons[r.reaction] || '👍'}</span><strong>${esc(r.name)}</strong><small>${esc(r.reaction)}</small></div>`).join('')
          : '<p>No reactions yet.</p>';
        modal.classList.add('open');
        return;
      }

      /* Comment drawer toggle (Comment button or stats count) */
      if (e.target.closest('.js-comment-btn') || e.target.closest('.js-stats-count')) {
        const box = card.querySelector('.feed-comments');
        if (box) {
          box.classList.toggle('open');
          if (box.classList.contains('open')) box.querySelector('input')?.focus();
        }
        return;
      }

      /* Comment Like (DB-backed) & Reply */
      const cLikeBtn = e.target.closest('.js-comment-like');
      if (cLikeBtn) {
        const cid = cLikeBtn.dataset.commentId;
        if (!cid) return;
        cLikeBtn.disabled = true;
        try {
          const res = await apiPost(`/comments/${cid}/like/`);
          if (res.ok) {
            cLikeBtn.classList.toggle('liked', res.liked);
            cLikeBtn.textContent = res.liked ? 'Liked' : 'Like';
            const pill = cLikeBtn.closest('.feed-comment-meta')?.querySelector('.js-comment-like-count');
            if (pill) {
              pill.textContent = `👍 ${res.likes_count}`;
              pill.hidden = res.likes_count === 0;
            }
          }
        } finally {
          cLikeBtn.disabled = false;
        }
        return;
      }
      const cReplyBtn = e.target.closest('.js-comment-reply');
      if (cReplyBtn) {
        const form = card.querySelector('.feed-comment-form');
        const replyBar = card.querySelector('.feed-comment-reply-bar');
        const targetEl = replyBar?.querySelector('.js-reply-target');
        if (form) form.dataset.parentId = cReplyBtn.dataset.commentId || '';
        if (targetEl) targetEl.textContent = cReplyBtn.dataset.author || '';
        replyBar?.classList.add('open');
        form?.querySelector('input')?.focus();
        return;
      }
      if (e.target.closest('.js-cancel-reply')) {
        const form = card.querySelector('.feed-comment-form');
        if (form) delete form.dataset.parentId;
        card.querySelector('.feed-comment-reply-bar')?.classList.remove('open');
        return;
      }

      /* Share modal */
      const shareBtn = e.target.closest('.js-share-btn');
      if (shareBtn && postId) {
        openShareModal(postId, post, card, container, currentOpts);
        return;
      }

      /* Save / Bookmark */
      const saveBtn = e.target.closest('.js-save-btn');
      if (saveBtn && postId) {
        saveBtn.disabled = true;
        try {
          const res = await apiPost(`/posts/${postId}/save/`);
          if (res.ok) {
            post.is_saved = res.saved;
            saveBtn.classList.toggle('is-saved', res.saved);
            const label = saveBtn.querySelector('span');
            if (label) label.textContent = res.saved ? 'Saved' : 'Save';
            const icon = saveBtn.querySelector('i, svg');
            if (icon) {
              const ni = document.createElement('i');
              ni.dataset.lucide = res.saved ? 'bookmark-check' : 'bookmark';
              icon.replaceWith(ni);
              refreshIcons();
            }
            showToast(res.saved ? 'Post saved!' : 'Removed from Saved Posts.');
            if (!res.saved && typeof currentOpts.onUnsave === 'function') {
              currentOpts.onUnsave(postId, card);
            }
            syncUnreadBadge();
          }
        } finally {
          saveBtn.disabled = false;
        }
        return;
      }

      /* Image lightbox */
      if (e.target.classList.contains('post-image')) {
        if (typeof currentOpts.onImageClick === 'function') {
          currentOpts.onImageClick(e.target.src, post.content || '');
        } else {
          openImageLightbox(e.target.src);
        }
      }
    });

    container.addEventListener('submit', async e => {
      const form = e.target.closest('.feed-comment-form');
      if (!form) return;
      e.preventDefault();
      const card = form.closest('.feed.card');
      const postId = card?.dataset.postId;
      const input = form.querySelector('input');
      const content = (input?.value || '').trim();
      if (!postId || (!content && !form._voiceBlob)) return;

      const btn = form.querySelector('button[type="submit"]');
      const parentId = form.dataset.parentId ? parseInt(form.dataset.parentId, 10) : null;
      if (btn) btn.disabled = true;
      try {
        let res;
        if (form._voiceBlob) {
          const fd = new FormData();
          fd.append('content', content);
          if (parentId) fd.append('parent_id', String(parentId));
          fd.append('voice_note', form._voiceBlob, `comment-${Date.now()}.${form._voiceExtension || 'webm'}`);
          const response = await fetch(`/posts/${postId}/comment/`, {
            method: 'POST',
            headers: { 'X-CSRFToken': getCSRF(), 'X-Requested-With': 'XMLHttpRequest' },
            body: fd,
          });
          res = await response.json();
        } else {
          res = await apiPost(`/posts/${postId}/comment/`, { content, parent_id: parentId });
        }
        if (res.ok && res.comment) {
          input.value = '';
          delete form._voiceBlob;
          delete form._voiceExtension;
          const voiceButton = form.querySelector('.js-comment-voice');
          if (voiceButton) voiceButton.style.color = '';
          delete form.dataset.parentId;
          card.querySelector('.feed-comment-reply-bar')?.classList.remove('open');
          const list = card.querySelector('.feed-comment-list');
          list?.insertAdjacentHTML('beforeend', renderCommentItem(res.comment));
          const post = card._postData || {};
          post.comments = post.comments || [];
          post.comments.push(res.comment);
          post.comments_count = res.comments_count;
          const stats = card.querySelector('.js-stats-count');
          if (stats) {
            const shares = post.shares || 0;
            stats.innerHTML = `${res.comments_count} comment${res.comments_count === 1 ? '' : 's'} &nbsp; ${shares} share${shares === 1 ? '' : 's'}`;
          }
          refreshIcons();
        }
      } finally {
        if (btn) btn.disabled = false;
      }
    });
  }

  document.addEventListener('click', e => {
    if (!e.target.closest('.post-more-wrap') && !e.target.closest('.js-more-action')) {
      document.querySelectorAll('.post-more-menu.open').forEach(m => m.classList.remove('open'));
    }
  });

  function mountFeed(container, posts, opts = {}) {
    if (!container) return;
    bindContainer(container, opts);

    /* Preserve open comment drawers and unsaved input text across background live-sync */
    const openComments = new Set();
    const draftComments = new Map();
    container.querySelectorAll('.feed.card').forEach(card => {
      const id = card.dataset.postId;
      if (card.querySelector('.feed-comments.open')) openComments.add(id);
      const val = card.querySelector('.feed-comment-form input')?.value;
      if (val) draftComments.set(id, val);
    });

    container.innerHTML = '';
    if (!posts || !posts.length) {
      container.appendChild(renderEmptyState(opts));
      refreshIcons();
      return;
    }
    posts.forEach(p => {
      const card = createPostCard(p);
      const pid = String(p.id);
      if (openComments.has(pid)) card.querySelector('.feed-comments')?.classList.add('open');
      if (draftComments.has(pid)) {
        const inp = card.querySelector('.feed-comment-form input');
        if (inp) inp.value = draftComments.get(pid);
      }
      container.appendChild(card);
    });
    setupFeedVideoAutoplay(container);
    refreshIcons();
  }

  let feedVideoObserver = null;

  function setupFeedVideoAutoplay(container) {
    feedVideoObserver?.disconnect();
    if (!('IntersectionObserver' in window)) return;
    const autoplayEnabled = (() => {
      try { return localStorage.getItem('nacos-video-autoplay') !== 'off'; }
      catch (_) { return true; }
    })();
    if (!autoplayEnabled) return;
    const autoMuteEnabled = (() => {
      try { return localStorage.getItem('nacos-video-auto-mute') === 'on'; }
      catch (_) { return false; }
    })();

    feedVideoObserver = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        const video = entry.target;
        if ((!entry.isIntersecting || entry.intersectionRatio < 0.55) && !video.paused) {
          video.pause();
        }
      });

      const visible = entries
        .filter(entry => entry.isIntersecting && entry.intersectionRatio >= 0.55)
        .sort((a, b) => b.intersectionRatio - a.intersectionRatio);
      if (!visible.length) return;
      const video = visible[0].target;
      if (document.hidden || video.paused === false) return;
      video.muted = autoMuteEnabled;
      stopOtherVideos(video);
      video.play().catch(error => {
        if (autoMuteEnabled || error?.name !== 'NotAllowedError') return;
        // Browsers can block audible autoplay before user interaction. Keep audio
        // enabled as the user's preference, without silently changing it.
      });
    }, { threshold: [0.55, 0.75] });

    container.querySelectorAll('video.post-image').forEach(video => feedVideoObserver.observe(video));
  }

  /* ─── Real-time Live Sync across Home, Saved Posts, Notifications & Badges ─── */
  function isUserTypingInFeed() {
    const active = document.activeElement;
    if (active && active.closest('.feed-comment-form')) return true;
    const playingVideo = Array.from(document.querySelectorAll('video.post-image')).find(video =>
      !video.paused && !video.ended
    );
    if (playingVideo) return true;
    const activeVideo = Array.from(document.querySelectorAll('video.post-image')).find(video =>
      document.activeElement === video || video.currentTime > 0
    );
    if (activeVideo) return true;
    const shareModal = document.getElementById('nacosShareModal');
    if (shareModal && shareModal.style.display === 'flex') return true;
    const homeModal = document.getElementById('homePostModal');
    if (homeModal && homeModal.style.display === 'flex') return true;
    return false;
  }

  async function runLiveSync() {
    if (document.visibilityState === 'hidden') return;
    await syncUnreadBadge();

    if (isUserTypingInFeed()) return;

    if (typeof window._refreshHomeFeed === 'function' && document.getElementById('postsContainer')) {
      await window._refreshHomeFeed();
    }
    if (typeof window._refreshSavedPosts === 'function' && document.getElementById('savedPostsContainer')) {
      await window._refreshSavedPosts();
    }
    if (typeof window._refreshNotifications === 'function' && document.getElementById('notifList')) {
      await window._refreshNotifications();
    }
  }

  if (!window._nacosLiveSyncStarted) {
    window._nacosLiveSyncStarted = true;
    setInterval(runLiveSync, 4000);
    document.addEventListener('visibilitychange', () => {
      if (document.visibilityState === 'visible') runLiveSync();
    });
    window.addEventListener('focus', runLiveSync);
  }

  window.NacosPosts = {
    createPostCard,
    renderEmptyState,
    mountFeed,
    bindContainer,
    updateNotifBadges,
    updateMsgBadges,
    updateFriendsBadges,
    updateSavedBadges,
    syncUnreadBadge,
    showToast,
    refreshIcons,
  };

  async function choosePostReaction(button) {
    const postId = button?.dataset.postId;
    if (!postId) return;
    document.querySelector('.post-reaction-picker')?.remove();
    const picker = document.createElement('div');
    picker.className = 'post-reaction-picker';
    const reactions = [
      ['like', '👍', 'Like'], ['love', '❤️', 'Love'], ['haha', '😂', 'Haha'],
      ['wow', '😮', 'Wow'], ['sad', '😢', 'Sad'], ['angry', '😡', 'Angry']
    ];
    picker.innerHTML = reactions.map(([key, icon, label]) =>
      `<button type="button" data-post-reaction="${key}" aria-label="${label}" title="${label}">${icon}</button>`
    ).join('');
    document.documentElement.appendChild(picker);
    const rect = button.getBoundingClientRect();
    const width = 248;
    picker.style.left = `${Math.max(8, Math.min(rect.left - 20, window.innerWidth - width - 8))}px`;
    picker.style.top = `${Math.max(8, rect.top - 58)}px`;
    picker.querySelectorAll('[data-post-reaction]').forEach(option => {
      option.addEventListener('click', async () => {
        const reaction = option.dataset.postReaction;
        const res = await apiPost(`/posts/${postId}/like/`, { reaction });
        if (res.ok) {
          button.classList.toggle('is-liked', res.liked);
          const span = button.querySelector('span');
          if (span) span.textContent = res.reaction ? ({like:'Liked',love:'Loved',haha:'Haha',wow:'Wow',sad:'Sad',angry:'Angry'}[res.reaction] || 'Liked') : 'Like';
          showToast(`${res.reaction || 'Like'} reaction set`);
        }
        picker.remove();
      });
    });
    setTimeout(() => {
      const close = ev => {
        if (!picker.contains(ev.target) && ev.target !== button) {
          picker.remove();
          document.removeEventListener('pointerdown', close);
        }
      };
      document.addEventListener('pointerdown', close);
    }, 0);
  }

  document.addEventListener('contextmenu', event => {
    const button = event.target.closest('.js-like-btn');
    if (!button) return;
    event.preventDefault();
    choosePostReaction(button);
  });

  let reactionLongPress;
  document.addEventListener('pointerdown', event => {
    const button = event.target.closest('.js-like-btn');
    if (!button) return;
    reactionLongPress = setTimeout(() => choosePostReaction(button), 650);
  });
  ['pointerup', 'pointercancel', 'pointerleave'].forEach(type => {
    document.addEventListener(type, () => clearTimeout(reactionLongPress));
  });

  /* ─── Global Facebook-style Edit Post Modal ───────────────────────── */
  function ensureEditModal() {
    if (document.getElementById('nacosEditPostModal')) return;
    const backdrop = document.createElement('div');
    backdrop.id = 'nacosEditPostModal';
    backdrop.setAttribute('role', 'dialog');
    backdrop.setAttribute('aria-modal', 'true');
    backdrop.setAttribute('aria-labelledby', 'nacosEditModalTitle');
    backdrop.style.cssText = [
      'display:none', 'position:fixed', 'inset:0', 'z-index:2147483100',
      'background:rgba(12,18,14,.58)', 'backdrop-filter:blur(4px)',
      'align-items:center', 'justify-content:center', 'padding:14px',
    ].join(';');

    backdrop.innerHTML = `
      <div style="background:#fff;border-radius:18px;width:100%;max-width:520px;
                  max-height:min(90dvh,calc(100dvh - 90px));display:flex;flex-direction:column;
                  box-shadow:0 24px 64px rgba(0,0,0,.3);animation:slideUpM .2s ease;overflow:hidden">
        <!-- Head -->
        <div style="position:relative;display:flex;align-items:center;justify-content:center;
                    padding:16px 20px;border-bottom:1px solid #e4ece4;flex-shrink:0">
          <h2 id="nacosEditModalTitle" style="margin:0;font-size:19px;font-weight:900;color:#101426;letter-spacing:-.02em">Edit post</h2>
          <button id="nacosEditModalClose" type="button" aria-label="Close"
            style="position:absolute;right:14px;top:50%;transform:translateY(-50%);
                   display:grid;place-items:center;width:36px;height:36px;border:0;
                   border-radius:50%;background:#eef2ef;color:#526158;cursor:pointer">
            <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24"
                 fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
              <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
            </svg>
          </button>
        </div>
        <!-- Author row -->
        <div id="nacosEditAuthorRow"
          style="display:flex;align-items:center;gap:12px;padding:14px 20px 6px;flex-shrink:0"></div>
        <!-- Body -->
        <div style="flex:1;overflow-y:auto;padding:10px 20px 14px;display:flex;flex-direction:column;gap:10px">
          <textarea id="nacosEditPostText"
            style="width:100%;border:0;background:transparent;font:700 18px 'Nunito Sans',Arial,sans-serif;
                   color:#101426;outline:none;resize:none;min-height:120px;line-height:1.5;padding:4px 0;
                   box-sizing:border-box"
            placeholder="What's on your mind?"></textarea>
          <!-- Current image preview (read-only) -->
          <div id="nacosEditImageWrap" style="display:none">
            <img id="nacosEditImagePreview"
              style="width:100%;max-height:220px;object-fit:cover;border-radius:12px;border:1px solid #e4ece4">
            <p style="margin:6px 0 0;font-size:12px;font-weight:700;color:#8fa096">
              Image cannot be changed when editing. Delete this post and create a new one to change the photo.
            </p>
          </div>
        </div>
        <!-- Audience + Footer -->
        <div style="padding:12px 20px;border-top:1px solid #e4ece4;flex-shrink:0;display:flex;align-items:center;gap:10px">
          <select id="nacosEditAudience"
            style="padding:7px 10px;border:1px solid #d4ded4;border-radius:8px;background:#f2f6f3;
                   color:#2c364c;font:800 12px 'Nunito Sans',Arial,sans-serif;cursor:pointer;outline:none">
            <option value="public">🌐 Public</option>
            <option value="friends">👥 Friends</option>
            <option value="only_me">🔒 Only me</option>
          </select>
          <button id="nacosEditCancelBtn" type="button"
            style="padding:10px 18px;border:1.5px solid #d4ded4;border-radius:10px;background:#fff;
                   font:800 13px 'Nunito Sans',Arial,sans-serif;cursor:pointer;color:#101426;margin-left:auto">
            Cancel
          </button>
          <button id="nacosEditSaveBtn" type="button" disabled
            style="padding:10px 24px;border:0;border-radius:10px;
                   background:linear-gradient(100deg,#05701e,#76dc3c);color:#fff;
                   font:800 13px 'Nunito Sans',Arial,sans-serif;cursor:pointer;opacity:.45">
            Save changes
          </button>
        </div>
      </div>`;

    document.body.appendChild(backdrop);

    // Wire close buttons
    const close = () => {
      backdrop.style.display = 'none';
      document.body.style.overflow = '';
    };
    document.getElementById('nacosEditModalClose').addEventListener('click', close);
    document.getElementById('nacosEditCancelBtn').addEventListener('click', close);
    backdrop.addEventListener('click', e => { if (e.target === backdrop) close(); });
    document.addEventListener('keydown', e => {
      if (e.key === 'Escape' && backdrop.style.display === 'flex') close();
    });

    // Enable save only when text changes
    const textarea = document.getElementById('nacosEditPostText');
    const saveBtn  = document.getElementById('nacosEditSaveBtn');
    textarea.addEventListener('input', () => {
      const hasText = !!textarea.value.trim();
      saveBtn.disabled = !hasText;
      saveBtn.style.opacity = hasText ? '1' : '.45';
    });
    document.getElementById('nacosEditAudience').addEventListener('change', () => {
      saveBtn.disabled = !textarea.value.trim();
      saveBtn.style.opacity = textarea.value.trim() ? '1' : '.45';
    });
  }

  function openGlobalEditModal(post, card) {
    ensureEditModal();
    const backdrop  = document.getElementById('nacosEditPostModal');
    const textarea  = document.getElementById('nacosEditPostText');
    const saveBtn   = document.getElementById('nacosEditSaveBtn');
    const audience  = document.getElementById('nacosEditAudience');
    const authorRow = document.getElementById('nacosEditAuthorRow');
    const imgWrap   = document.getElementById('nacosEditImageWrap');
    const imgPrev   = document.getElementById('nacosEditImagePreview');

    // Fill author row
    const avatarSrc = window.CURRENT_USER_AVATAR || '';
    const userName  = window.CURRENT_USER_NAME  || 'You';
    authorRow.innerHTML = avatarSrc
      ? `<img src="${esc(avatarSrc)}" alt="${esc(userName)}"
           style="width:46px;height:46px;border-radius:50%;object-fit:cover;border:2px solid #e8f0e8;flex-shrink:0">`
      : `<span style="width:46px;height:46px;border-radius:50%;background:#e1f6e5;color:#087832;
                       display:grid;place-items:center;flex-shrink:0">
           <svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 24 24"
                fill="none" stroke="currentColor" stroke-width="2.5">
             <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
             <circle cx="12" cy="7" r="4"/>
           </svg>
         </span>`;
    authorRow.innerHTML += `<div style="font:900 15px 'Nunito Sans',Arial,sans-serif;color:#101426">${esc(userName)}</div>`;

    // Pre-fill content
    textarea.value = post.content || '';
    audience.value = post.audience || 'public';
    const hasText = !!textarea.value.trim();
    saveBtn.disabled = !hasText;
    saveBtn.style.opacity = hasText ? '1' : '.45';

    // Show image if post has one
    if (post.image_url) {
      imgPrev.src = post.image_url;
      imgWrap.style.display = 'block';
    } else {
      imgWrap.style.display = 'none';
    }

    // Open
    backdrop.style.display = 'flex';
    document.body.style.overflow = 'hidden';
    textarea.focus();
    textarea.setSelectionRange(textarea.value.length, textarea.value.length);

    // Save handler — replace each time so we don't accumulate listeners
    const newSaveBtn = saveBtn.cloneNode(true);
    saveBtn.parentNode.replaceChild(newSaveBtn, saveBtn);
    // re-wire enable/disable after clone
    document.getElementById('nacosEditPostText').addEventListener('input', () => {
      const t = document.getElementById('nacosEditPostText');
      const s = document.getElementById('nacosEditSaveBtn');
      s.disabled = !t.value.trim();
      s.style.opacity = t.value.trim() ? '1' : '.45';
    });
    document.getElementById('nacosEditSaveBtn').disabled = !hasText;
    document.getElementById('nacosEditSaveBtn').style.opacity = hasText ? '1' : '.45';

    document.getElementById('nacosEditSaveBtn').addEventListener('click', async () => {
      const btn      = document.getElementById('nacosEditSaveBtn');
      const content  = document.getElementById('nacosEditPostText').value.trim();
      const aud      = document.getElementById('nacosEditAudience').value;
      if (!content) return;
      btn.disabled = true;
      btn.textContent = 'Saving…';
      btn.style.opacity = '.6';
      const res = await apiPost(`/posts/${post.id}/edit/`, { content, audience: aud });
      if (res.ok && res.post) {
        const updatedCard = createPostCard(res.post);
        card.replaceWith(updatedCard);
        refreshIcons();
        backdrop.style.display = 'none';
        document.body.style.overflow = '';
        showToast('Post updated.');
      } else {
        showToast(res.error || 'Could not update post.');
        btn.disabled = false;
        btn.textContent = 'Save changes';
        btn.style.opacity = '1';
      }
    });
  }
  window.openGlobalEditModal = openGlobalEditModal;
})();
