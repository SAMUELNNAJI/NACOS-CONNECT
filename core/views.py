import json
import datetime
import html
import re
from pathlib import Path

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import F, Q
from django.http import JsonResponse
from django.http import HttpResponse
from django.contrib.staticfiles import finders
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from .forms import ProductForm, PostForm
from .video_processing import compress_video
from .video_processing import MAX_BYTES
from .models import (
    CommentLike,
    CommunityGroup,
    Friend,
    GroupMembership,
    GroupPost,
    LibraryResource,
    Message,
    Notification,
    Post,
    PostComment,
    PostLike,
    Product,
    SavedPost,
)


def seo_landing(request):
    return render(request, "core/seo.html")


def robots_txt(request):
    content = (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /admin/\n"
        "Disallow: /auth/password-reset/\n"
        f"Sitemap: {request.build_absolute_uri('/sitemap.xml')}\n"
    )
    return HttpResponse(content, content_type="text/plain")


def sitemap_xml(request):
    paths = [
        ("", "1.0", "daily"),
        ("seo/", "0.9", "weekly"),
        ("auth/login/", "0.8", "monthly"),
        ("auth/register/", "0.8", "monthly"),
        ("help/", "0.6", "monthly"),
    ]
    origin = request.build_absolute_uri("/").rstrip("/")
    urls = "".join(
        "<url>"
        f"<loc>{html.escape(origin + '/' + path)}</loc>"
        f"<changefreq>{changefreq}</changefreq>"
        f"<priority>{priority}</priority>"
        "</url>"
        for path, priority, changefreq in paths
    )
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        f"{urls}</urlset>"
    )
    return HttpResponse(xml, content_type="application/xml")


def _academic_inline_html(text):
    text = html.escape(text or "")
    text = re.sub(r"^#{1,6}\s*", "", text)
    text = re.sub(r"^[\-*•]+\s*", "", text)
    text = text.replace("|", " ")
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = text.replace("*", "")
    text = re.sub(r"`(.+?)`", r"<code>\1</code>", text)
    return text


def _markdown_table_html(lines):
    rows = [line.strip().strip("|").split("|") for line in lines]
    rows = [[cell.strip() for cell in row] for row in rows if row]
    if len(rows) < 2:
        return ""
    separator_index = next(
        (
            i for i, row in enumerate(rows)
            if row and all(re.fullmatch(r"\s*:?-{3,}:?\s*", cell) for cell in row)
        ),
        None,
    )
    if separator_index is None:
        head = rows[0]
        body = rows[1:]
    else:
        head = rows[separator_index - 1] if separator_index else rows[0]
        body = rows[separator_index + 1:]
    if not head or len(head) < 2:
        return ""
    thead = "<thead><tr>" + "".join(f"<th>{_academic_inline_html(cell)}</th>" for cell in head) + "</tr></thead>"
    tbody = "<tbody>" + "".join(
        "<tr>" + "".join(f"<td>{_academic_inline_html(cell)}</td>" for cell in row) + "</tr>"
        for row in body
    ) + "</tbody>"
    return f'<table class="ai-academic-table">{thead}{tbody}</table>'


def _academic_document_blocks(text):
    text = (text or "").replace("\r\n", "\n").replace("\r", "\n")
    lines = text.split("\n")
    blocks = []
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        # Fenced code blocks (```...```) → rendered as a screen/output diagram box
        if line.startswith("```"):
            i += 1
            code_lines = []
            while i < len(lines):
                if lines[i].strip().startswith("```"):
                    i += 1
                    break
                code_lines.append(lines[i])
                i += 1
            code_content = html.escape("\n".join(code_lines))
            blocks.append(f'<pre class="ai-output-diagram"><code>{code_content}</code></pre>')
            continue
        if "|" in line and re.search(r"\|", line):
            table_lines = []
            while i < len(lines) and "|" in lines[i]:
                candidate = lines[i].strip()
                if candidate and not re.match(r"^#{1,6}\s", candidate):
                    table_lines.append(candidate)
                i += 1
            table = _markdown_table_html(table_lines)
            if table:
                blocks.append(table)
            elif table_lines:
                blocks.append("<p>" + _academic_inline_html(" ".join(table_lines)) + "</p>")
            continue
        heading_match = re.match(r"^(#{1,6})\s*(.+)$", line)
        if heading_match:
            level = min(len(heading_match.group(1)) + 1, 3)
            heading_text = re.sub(r"\|[\s:-]+\|", " ", heading_match.group(2))
            blocks.append(f"<h{level}>{_academic_inline_html(heading_text)}</h{level}>")
            i += 1
            continue
        if re.match(r"^[-*•]\s+", line):
            items = []
            while i < len(lines):
                item = lines[i].strip()
                if not re.match(r"^[-*•]\s+", item):
                    break
                items.append(re.sub(r"^[-*•]\s+", "", item))
                i += 1
            blocks.append("<ul>" + "".join(f"<li>{_academic_inline_html(item)}</li>" for item in items) + "</ul>")
            continue
        paragraph = [line]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if not nxt or "|" in nxt or re.match(r"^#{1,6}\s+", nxt) or re.match(r"^[-*•]\s+", nxt) or nxt.startswith("```"):
                break
            paragraph.append(nxt)
            i += 1
        blocks.append(f"<p>{_academic_inline_html(' '.join(paragraph))}</p>")
    return blocks


def _paginate_academic_blocks(blocks, page_count):
    page_count = max(1, page_count)
    if not blocks:
        return ["" for _ in range(page_count)]

    # 500 words per page (slightly under 550 max) gives breathing room at the bottom
    # before the page break — pages won't look stuffed to the edge.
    WORDS_PER_PAGE = 500
    MIN_FILL = 0.80  # break only when page is at least 80% full

    # Chapter-level headings (<h2>) always start on a fresh page.
    # This regex matches blocks that are a standalone <h2> tag (chapter headings).
    import re as _re
    def _is_chapter_heading(block):
        return bool(_re.match(r"^\s*<h2[^>]*>", block.strip(), _re.IGNORECASE))

    plain_lengths = []
    for block in blocks:
        plain = _re.sub(r"<[^>]+>", " ", block)
        plain_lengths.append(len(_re.findall(r"\S+", plain)))

    total_words = sum(plain_lengths)
    target_words = max(WORDS_PER_PAGE, (total_words + page_count - 1) // page_count)

    pages = []
    current = []
    current_words = 0

    for block, word_count in zip(blocks, plain_lengths):
        # Once we've filled all requested pages, pile remaining onto last page
        if len(pages) >= page_count - 1:
            current.append(block)
            current_words += word_count
            continue

        # Chapter heading → always break to a new page (unless nothing is on the current page yet)
        if _is_chapter_heading(block) and current:
            pages.append("".join(current))
            current = [block]
            current_words = word_count
            continue

        # Normal block: break when page is sufficiently full and next block would overflow
        filled_enough = current_words >= target_words * MIN_FILL
        would_overflow = current_words + word_count > target_words
        if current and filled_enough and would_overflow:
            pages.append("".join(current))
            current = [block]
            current_words = word_count
        else:
            current.append(block)
            current_words += word_count

    if current:
        pages.append("".join(current))
    return pages[:page_count]


def _extract_academic_headings(text):
    headings = []
    for line in (text or "").splitlines():
        match = re.match(r"^(#{1,6})\s*(.+)$", line.strip())
        if match:
            title = _academic_inline_html(match.group(2))
            headings.append(title)
    return headings[:80]


def _title_page_html(topic, department, course):
    def esc(value):
        return html.escape(value or "")
    return (
        '<div class="ai-standard-title-page">'
        '<p class="ai-title-kind">A PROJECT REPORT</p>'
        f'<h1>{esc(topic or "Academic Project")}</h1>'
        '<p class="ai-title-submission">A Research Project Submitted</p>'
        '<p>in partial fulfilment of the requirements for the award of the appropriate academic qualification</p>'
        f'<p class="ai-title-department"><strong>Department:</strong> {esc(department or "Department")}</p>'
        f'<p><strong>Course of Study:</strong> {esc(course or "Course of Study")}</p>'
        '<div class="ai-title-byline">BY<br><strong>STUDENT NAME</strong><br>MATRICULATION NUMBER</div>'
        '<p class="ai-title-institution">KENULE BEESON SARO-WIWA POLYTECHNIC</p>'
        '<p class="ai-title-year">Year 2026</p>'
        '</div>'
    )


def _table_of_contents_html(headings):
    standard = [
        ("Title Page", 1),
        ("Declaration", 2),
        ("Certification", 3),
        ("Dedication", 4),
        ("Acknowledgements", 5),
        ("Abstract", 6),
        ("Table of Contents", 7),
        ("List of Figures", 8),
        ("List of Tables", 9),
    ]
    # Content headings start at page 10 (after title + TOC pages)
    content_start = 10
    rows = []
    for title, pg in standard:
        rows.append(f'<div class="ai-toc-row"><span>{title}</span><i></i><b>{pg}</b></div>')
    for i, title in enumerate(headings or []):
        rows.append(f'<div class="ai-toc-row"><span>{title}</span><i></i><b>{content_start + i}</b></div>')

    # Split into pages of ~28 rows each so the TOC never overflows a single page
    ROWS_PER_PAGE = 28
    pages = []
    for chunk_start in range(0, max(1, len(rows)), ROWS_PER_PAGE):
        chunk = rows[chunk_start:chunk_start + ROWS_PER_PAGE]
        header = '<h1>TABLE OF CONTENTS</h1>' if chunk_start == 0 else '<h2 class="ai-toc-continued">TABLE OF CONTENTS (continued)</h2>'
        pages.append('<div class="ai-standard-toc">' + header + "".join(chunk) + "</div>")
    return pages  # list of page HTML strings


@login_required
def post_detail(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    return redirect(f"{reverse('core:home')}?post={post.id}")


def _absolute_share_url(request, url, fallback="/static/images/nacos-app-icon-512.png"):
    if not url:
        url = fallback
    if url.startswith(("http://", "https://")):
        return url
    return request.build_absolute_uri(url)


def share_post_preview(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    author_name = post.author.get_full_name() or post.author.username
    post_image = post.image.url if post.image else post.image_url
    if post.audience != "public":
        post_image = ""
    image = _absolute_share_url(request, post_image)
    description = (post.content or f"{author_name} shared an update").strip()
    if len(description) > 300:
        description = description[:297] + "..."
    return render(request, "social/share_preview.html", {
        "share_title": f"{author_name} on NACOS Connect",
        "share_description": description,
        "share_image": image,
        "share_type": "article",
        "destination": f"/?post={post.id}",
    })


def share_profile_preview(request, username):
    profile_user = get_object_or_404(User, username=username)
    profile_obj = _get_profile(profile_user)
    display_name = profile_user.get_full_name() or profile_user.username
    image = _absolute_share_url(request, profile_obj.get_avatar_url())
    description = profile_obj.bio or f"View {display_name}'s profile on NACOS Connect."
    return render(request, "social/share_preview.html", {
        "share_title": f"{display_name} | NACOS Connect",
        "share_description": description,
        "share_image": image,
        "share_type": "profile",
        "destination": f"/profile/{profile_user.username}/",
    })


def pwa_manifest(request):
    manifest_path = finders.find("manifest.webmanifest")
    if manifest_path:
        content = Path(manifest_path).read_text(encoding="utf-8")
    else:
        content = json.dumps({
            "name": "NACOS Connect",
            "short_name": "NACOS",
            "start_url": "/",
            "scope": "/",
            "display": "standalone",
            "icons": [
                {"src": "/static/images/nacos-app-icon-192.png", "sizes": "192x192", "type": "image/png"},
                {"src": "/static/images/nacos-app-icon-512.png", "sizes": "512x512", "type": "image/png"},
            ],
        })
    return HttpResponse(content, content_type="application/manifest+json")


def pwa_service_worker(request):
    sw_path = finders.find("sw.js")
    content = Path(sw_path).read_text(encoding="utf-8") if sw_path else ""
    return HttpResponse(content, content_type="application/javascript")


def _visible_posts_qs(viewer):
    """Return campus-visible posts, public group posts, and private group posts for members."""
    campus_posts = Q(group__isnull=True) & (Q(author=viewer) | ~Q(audience="only_me"))
    visible_group_posts = Q(group__isnull=False) & (
        Q(group__privacy="public") | Q(group__memberships__user=viewer)
    )
    return (
        Post.objects.filter(campus_posts | visible_group_posts, is_removed=False)
        .select_related("author", "group", "shared_post", "shared_post__author")
        .prefetch_related("likes", "comments__author", "comments__parent__author", "comments__likes", "saved_by")
        .distinct()
        .order_by("-created_at", "-id")
    )


@login_required
def home(request):
    visible_posts = _visible_posts_qs(request.user)
    posts = [_serialize_post(p, request.user) for p in visible_posts[:30]]
    return render(
        request,
        "core/home.html",
        {
            "posts": posts,
            "posts_json": json.dumps(posts),
            "posts_has_more": visible_posts[30:31].exists(),
        },
    )


def _get_profile(user):
    from authentication.models import MemberProfile
    profile_obj, _ = MemberProfile.objects.get_or_create(
        user=user, defaults={"department": "computer-science"}
    )
    return profile_obj


def _format_local_time(value, format_string):
    """Format timestamps in the project's Africa/Lagos timezone."""
    return timezone.localtime(value).strftime(format_string)


def _serialize_comment(comment, viewer=None):
    author_profile = _get_profile(comment.author)
    likes_qs = comment.likes.all()
    likes_count = len(likes_qs)
    is_liked = bool(viewer and any(lk.user_id == viewer.id for lk in likes_qs))
    parent_author = ""
    if comment.parent_id and comment.parent:
        parent_author = comment.parent.author.get_full_name() or comment.parent.author.username
    return {
        "id": comment.id,
        "author": comment.author.get_full_name() or comment.author.username,
        "author_username": comment.author.username,
        "author_avatar": author_profile.get_avatar_url(),
        "content": comment.content,
        "voice_url": comment.voice_note.url if comment.voice_note else "",
        "parent_id": comment.parent_id,
        "parent_author": parent_author,
        "likes_count": likes_count,
        "is_liked": is_liked,
        "created_at": _format_local_time(comment.created_at, "%b %d • %I:%M %p"),
        "can_delete": False,
    }


def _serialize_shared_post(sp):
    if not sp:
        return None
    sp_profile = _get_profile(sp.author)
    return {
        "id": sp.id,
        "author": sp.author.get_full_name() or sp.author.username,
        "author_username": sp.author.username,
        "author_url": reverse("core:profile_user", args=[sp.author.username]),
        "department": sp_profile.get_department_display(),
        "avatar_url": sp_profile.get_avatar_url(),
        "content": sp.content,
        "post_type": sp.post_type,
        "image_url": sp.image.url if sp.image else sp.image_url,
        "feeling": sp.get_feeling(),
        "event_text": sp.get_event_text(),
        "created_at": _format_local_time(sp.created_at, "%b %d, %Y • %I:%M %p"),
    }


def _serialize_post(post, viewer):
    author_profile = _get_profile(post.author)
    comments_qs = post.comments.select_related("author", "parent__author").prefetch_related("likes").all()
    comments_data = []
    for c in comments_qs:
        item = _serialize_comment(c, viewer)
        item["can_delete"] = (c.author_id == viewer.id or post.author_id == viewer.id)
        comments_data.append(item)

    reactions = [
        {
            "id": lk.user_id,
            "name": lk.user.get_full_name() or lk.user.username,
            "reaction": lk.reaction,
        }
        for lk in post.likes.select_related("user").all()
    ]
    viewer_reaction = next((r["reaction"] for r in reactions if r["id"] == viewer.id), "")
    group_data = None
    if post.group_id:
        is_joined = GroupMembership.objects.filter(group=post.group, user=viewer).exists()
        group_data = {
            "id": post.group_id,
            "name": post.group.name,
            "privacy": post.group.privacy,
            "cover_url": post.group.get_cover_url(),
            "url": reverse("core:group_detail", args=[post.group_id]),
            "join_url": reverse("core:toggle_group_join", args=[post.group_id]),
            "is_joined": is_joined,
        }
    return {
        "id": post.id,
        "author": post.author.get_full_name() or post.author.username,
        "author_username": post.author.username,
        "author_url": reverse("core:profile_user", args=[post.author.username]),
        "author_id": post.author.id,
        "department": author_profile.get_department_display(),
        "avatar_url": author_profile.get_avatar_url(),
        "content": post.content,
        "post_type": post.post_type,
        "image_url": post.image.url if post.image else post.image_url,
        "feeling": post.get_feeling(),
        "event_text": post.get_event_text(),
        "audience": post.audience,
        "created_at": _format_local_time(post.created_at, "%b %d, %Y • %I:%M %p"),
        "likes": post.likes.count(),
        "comments_count": len(comments_data),
        "comments": comments_data,
        "shares": post.shares_count,
        "is_liked": any(lk.user_id == viewer.id for lk in post.likes.all()),
        "viewer_reaction": viewer_reaction,
        "reactions": reactions,
        "is_saved": any(sv.user_id == viewer.id for sv in post.saved_by.all()),
        "can_edit": post.author_id == viewer.id,
        "shared_post": _serialize_shared_post(post.shared_post),
        "group": group_data,
    }


def _create_notification(recipient, actor, notif_type, message, post=None):
    if not recipient or recipient.id == actor.id:
        return
    Notification.objects.create(
        recipient=recipient,
        actor=actor,
        notif_type=notif_type,
        post=post,
        message=message[:255],
    )


@login_required
@require_http_methods(["POST"])
def create_post(request):
    """Create a new post. Accepts JSON or multipart/form-data."""
    is_multipart = request.content_type and "multipart" in request.content_type

    if is_multipart:
        content = (request.POST.get("content") or "").strip()
        post_type = request.POST.get("post_type", "text")
        image = request.FILES.get("image")
        image_url = (request.POST.get("image_url") or "").strip()
        feeling_emoji = (request.POST.get("feeling_emoji") or "").strip()
        feeling_label = (request.POST.get("feeling_label") or "").strip()
        event_title = (request.POST.get("event_title") or "").strip()
        event_date = request.POST.get("event_date") or None
        event_location = (request.POST.get("event_location") or "").strip()
        audience = request.POST.get("audience", "public")
    else:
        try:
            data = json.loads(request.body)
        except (json.JSONDecodeError, ValueError):
            return JsonResponse({"error": "Invalid JSON"}, status=400)
        content = (data.get("content") or "").strip()
        post_type = data.get("post_type", "text")
        image = None
        image_url = (data.get("image_url") or "").strip()
        feeling_emoji = (data.get("feeling_emoji") or "").strip()
        feeling_label = (data.get("feeling_label") or "").strip()
        event_title = (data.get("event_title") or "").strip()
        event_date = data.get("event_date") or None
        event_location = (data.get("event_location") or "").strip()
        audience = data.get("audience", "public")

    if not content and not image and not image_url and not event_title:
        return JsonResponse({"error": "Post cannot be empty"}, status=400)

    if image:
        content_type = getattr(image, "content_type", "") or ""
        if content_type.startswith("video/") or post_type == "video":
            post_type = "video"
            if getattr(image, "size", 0) > MAX_BYTES:
                try:
                    compressed = compress_video(image)
                except RuntimeError as exc:
                    return JsonResponse({"error": str(exc)}, status=422)
                if compressed is None:
                    return JsonResponse(
                        {
                            "error": "The video could not be compressed to 25 MB or less.",
                            "video_limit": True,
                        },
                        status=413,
                    )
                image = compressed
        else:
            post_type = "photo"

    try:
        post = Post.objects.create(
            author=request.user,
            content=content,
            post_type=post_type,
            image=image,
            image_url=image_url,
            feeling_emoji=feeling_emoji,
            feeling_label=feeling_label,
            event_title=event_title,
            event_date=event_date or None,
            event_location=event_location,
            audience=audience,
        )
    except (OSError, IOError) as exc:
        return JsonResponse(
            {"error": f"Video storage failed: {exc}"},
            status=502,
        )

    # Notify all accepted friends when user publishes a post (unless only_me)
    if post.audience != "only_me":
        actor_name = request.user.get_full_name() or request.user.username
        snippet = (post.content or post.event_title or "a photo")[:70]
        if len(post.content or "") > 70:
            snippet += "…"
        notifs = [
            Notification(
                recipient=friend,
                actor=request.user,
                notif_type="friend_post",
                post=post,
                message=f'{actor_name} shared a new post: "{snippet}"',
            )
            for friend in Friend.get_friends(request.user)
            if friend.id != request.user.id
        ]
        if notifs:
            Notification.objects.bulk_create(notifs)

    post.refresh_from_db()
    return JsonResponse({
        "ok": True,
        "post": _serialize_post(post, request.user),
    })


@login_required
@require_http_methods(["GET"])
def list_posts(request):
    """Return JSON list of posts for the feed."""
    posts = _visible_posts_qs(request.user)
    limit_param = request.GET.get("limit")
    if limit_param is None:
        return JsonResponse({"posts": [_serialize_post(p, request.user) for p in posts]})

    try:
        limit = int(limit_param)
        offset = int(request.GET.get("offset", "0"))
    except ValueError:
        return JsonResponse({"error": "Limit and offset must be integers."}, status=400)
    if limit < 1 or limit > 100 or offset < 0:
        return JsonResponse({"error": "Limit must be between 1 and 100 and offset cannot be negative."}, status=400)

    page = list(posts[offset:offset + limit + 1])
    has_more = len(page) > limit
    return JsonResponse({
        "posts": [_serialize_post(post, request.user) for post in page[:limit]],
        "has_more": has_more,
        "next_offset": offset + min(len(page), limit),
    })


@login_required
@require_http_methods(["POST"])
def like_post(request, post_id):
    """Toggle or update a reaction on a post."""
    post = get_object_or_404(Post, id=post_id)
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, ValueError):
        data = {}
    reaction = (data.get("reaction") or "like").strip()[:20]
    like = PostLike.objects.filter(user=request.user, post=post).first()
    if like:
        if like.reaction == reaction:
            like.delete()
            return JsonResponse({"ok": True, "liked": False, "likes": post.likes.count()})
        like.reaction = reaction
        like.save(update_fields=["reaction"])
        return JsonResponse({"ok": True, "liked": True, "likes": post.likes.count(), "reaction": reaction})
    like = PostLike.objects.create(user=request.user, post=post, reaction=reaction)
    actor_name = request.user.get_full_name() or request.user.username
    _create_notification(
        post.author,
        request.user,
        "like",
        f"{actor_name} liked your post.",
        post=post,
    )
    return JsonResponse({"ok": True, "liked": True, "likes": post.likes.count(), "reaction": reaction})


@login_required
@require_http_methods(["POST"])
def comment_post(request, post_id):
    """Add a comment (or reply) to a post."""
    post = get_object_or_404(Post, id=post_id)
    is_multipart = request.content_type and "multipart" in request.content_type
    if is_multipart:
        content = (request.POST.get("content") or "").strip()[:1000]
        voice = request.FILES.get("voice_note")
        parent_id = request.POST.get("parent_id")
    else:
        try:
            data = json.loads(request.body)
        except (json.JSONDecodeError, ValueError):
            return JsonResponse({"error": "Invalid JSON"}, status=400)
        content = (data.get("content") or "").strip()[:1000]
        voice = None
        parent_id = data.get("parent_id")
    if not content and not voice:
        return JsonResponse({"error": "Comment cannot be empty"}, status=400)

    parent = None
    if parent_id:
        parent = PostComment.objects.filter(id=parent_id, post=post).select_related("author").first()

    comment = PostComment.objects.create(post=post, author=request.user, parent=parent, content=content, voice_note=voice)
    actor_name = request.user.get_full_name() or request.user.username

    if parent:
        _create_notification(
            parent.author,
            request.user,
            "comment_reply",
            f'{actor_name} replied to your comment: "{content[:60]}"',
            post=post,
        )
        if post.author_id != parent.author_id:
            _create_notification(
                post.author,
                request.user,
                "comment",
                f'{actor_name} commented on your post: "{content[:60]}"',
                post=post,
            )
    else:
        _create_notification(
            post.author,
            request.user,
            "comment",
            f'{actor_name} commented: "{content[:60]}"',
            post=post,
        )

    item = _serialize_comment(comment, request.user)
    item["can_delete"] = True
    return JsonResponse({"ok": True, "comment": item, "comments_count": post.comments.count()})


@login_required
@require_http_methods(["POST"])
def like_comment(request, comment_id):
    """Toggle like on a comment and notify comment author."""
    comment = get_object_or_404(PostComment.objects.select_related("author", "post"), id=comment_id)
    like, created = CommentLike.objects.get_or_create(user=request.user, comment=comment)
    if not created:
        like.delete()
        return JsonResponse({"ok": True, "liked": False, "likes_count": comment.likes.count()})

    actor_name = request.user.get_full_name() or request.user.username
    _create_notification(
        comment.author,
        request.user,
        "comment_like",
        f'{actor_name} liked your comment: "{comment.content[:50]}"',
        post=comment.post,
    )
    return JsonResponse({"ok": True, "liked": True, "likes_count": comment.likes.count()})


@login_required
@require_http_methods(["POST"])
def share_post(request, post_id):
    """Share a post (repost to feed, send to friend in chat, or copy link)."""
    post = get_object_or_404(Post, id=post_id)
    target = post.shared_post or post  # always reference root post if reposting a repost

    try:
        body = json.loads(request.body) if request.body else {}
    except (json.JSONDecodeError, ValueError):
        body = {}

    mode = body.get("mode") or "copy"
    caption = (body.get("caption") or "").strip()[:1000]
    recipient_id = body.get("recipient_id")

    Post.objects.filter(id=post.id).update(shares_count=F("shares_count") + 1)
    if target.id != post.id:
        Post.objects.filter(id=target.id).update(shares_count=F("shares_count") + 1)
    post.refresh_from_db(fields=["shares_count"])

    actor_name = request.user.get_full_name() or request.user.username

    if mode == "repost":
        audience = body.get("audience") if body.get("audience") in ("public", "friends", "only_me") else "public"
        repost = Post.objects.create(
            author=request.user,
            content=caption,
            post_type="text",
            shared_post=target,
            audience=audience,
        )
        _create_notification(
            target.author,
            request.user,
            "share",
            f"{actor_name} shared your post.",
            post=repost,
        )
        if audience != "only_me":
            notifs = [
                Notification(
                    recipient=friend,
                    actor=request.user,
                    notif_type="friend_post",
                    post=repost,
                    message=f"{actor_name} shared a post.",
                )
                for friend in Friend.get_friends(request.user)
                if friend.id not in (request.user.id, target.author_id)
            ]
            if notifs:
                Notification.objects.bulk_create(notifs)
        repost.refresh_from_db()
        return JsonResponse({
            "ok": True,
            "mode": "repost",
            "shares": post.shares_count,
            "repost": _serialize_post(repost, request.user),
        })

    if mode == "message" and recipient_id:
        recipient = get_object_or_404(User, id=recipient_id)
        if not Friend.are_friends(request.user, recipient):
            return JsonResponse({"error": "You can only share to friends."}, status=403)
        target_author = target.author.get_full_name() or target.author.username
        preview = (target.content or target.event_title or "a photo post")[:120]
        msg_text = f"Shared a post by {target_author}: \"{preview}\""
        if caption:
            msg_text = f"{caption}\n\n— {msg_text}"
        Message.objects.create(sender=request.user, recipient=recipient, content=msg_text, shared_post=target)
        _create_notification(
            recipient,
            request.user,
            "message",
            f"{actor_name} shared a post with you in chat.",
            post=target,
        )
        _create_notification(
            target.author,
            request.user,
            "share",
            f"{actor_name} shared your post.",
            post=target,
        )
        return JsonResponse({
            "ok": True,
            "mode": "message",
            "shares": post.shares_count,
            "recipient_name": recipient.get_full_name() or recipient.username,
        })

    _create_notification(
        target.author,
        request.user,
        "share",
        f"{actor_name} shared your post.",
        post=target,
    )
    return JsonResponse({"ok": True, "mode": "copy", "shares": post.shares_count})


@login_required
@require_http_methods(["POST"])
def save_post(request, post_id):
    """Toggle saving a post for the current user."""
    post = get_object_or_404(Post, id=post_id)
    saved, created = SavedPost.objects.get_or_create(user=request.user, post=post)
    if not created:
        saved.delete()
        return JsonResponse({"ok": True, "saved": False})
    actor_name = request.user.get_full_name() or request.user.username
    _create_notification(
        post.author,
        request.user,
        "save",
        f"{actor_name} saved your post.",
        post=post,
    )
    return JsonResponse({"ok": True, "saved": True})


@login_required
@require_http_methods(["POST"])
def edit_post(request, post_id):
    """Update a post's content or audience (author only)."""
    post = get_object_or_404(Post, id=post_id, author=request.user)
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, ValueError):
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    content = (data.get("content") or "").strip()
    if not content and not post.image and not post.image_url:
        return JsonResponse({"error": "Post cannot be empty"}, status=400)
    post.content = content
    if "audience" in data and data["audience"] in ("public", "friends", "only_me"):
        post.audience = data["audience"]
    post.save()
    return JsonResponse({"ok": True, "post": _serialize_post(post, request.user)})


@login_required
@require_http_methods(["POST"])
def delete_post(request, post_id):
    """Delete a post (author only)."""
    post = get_object_or_404(Post, id=post_id, author=request.user)
    if post.image:
        post.image.delete(save=False)
    post.delete()
    return JsonResponse({"ok": True})


@login_required
def explore(request):
    friends_list = Friend.get_friends(request.user)
    friend_ids = {f.id for f in friends_list}
    pending_pairs = Friend.objects.filter(
        Q(from_user=request.user) | Q(to_user=request.user),
        status="pending",
    ).values_list("from_user_id", "to_user_id")
    pending_user_ids = {
        uid for pair in pending_pairs for uid in pair if uid != request.user.id
    }

    suggested_users = (
        User.objects.exclude(id=request.user.id)
        .exclude(id__in=friend_ids)
        .filter(profile__isnull=False)
        .select_related("profile")
        .order_by("-date_joined")[:8]
    )

    featured_products = Product.objects.filter(is_removed=False).select_related("seller")[:4]
    explore_posts = [
        _serialize_post(p, request.user)
        for p in _visible_posts_qs(request.user)[:25]
    ]
    initial_topic = (request.GET.get("topic") or "").strip().lstrip("#")
    initial_query = (request.GET.get("q") or "").strip()[:120]

    return render(
        request,
        "core/home.html",
        {
            "page_template": "core/explore_content.html",
            "page_styles": "css/explore.css",
            "active_page": "explore",
            "suggested_users": suggested_users,
            "pending_user_ids": pending_user_ids,
            "featured_products": featured_products,
            "explore_posts": explore_posts,
            "explore_posts_json": json.dumps(explore_posts),
            "initial_topic": initial_topic,
            "initial_query": initial_query,
        },
    )


@login_required
def marketplace(request):
    PAGE_SIZE = 12
    page = max(1, int(request.GET.get("page", 1)))
    offset = (page - 1) * PAGE_SIZE
    qs = Product.objects.filter(is_removed=False).select_related("seller").order_by("-created_at")
    total = qs.count()
    has_more = (offset + PAGE_SIZE) < total
    products_page = qs[offset: offset + PAGE_SIZE]
    if request.GET.get("format") == "json":
        items = [
            {
                "id": p.id,
                "title": p.title,
                "description": p.description[:105] if p.description else "",
                "price": str(p.price),
                "category": p.category,
                "category_display": p.get_category_display(),
                "image_url": p.image_url or "",
                "contact": p.contact,
                "created_at": p.created_at.isoformat(),
                "seller_id": p.seller_id,
                "seller_name": p.seller.get_full_name() or p.seller.username,
                "seller_username": p.seller.username,
                "seller_avatar": _get_profile(p.seller).get_avatar_url(),
                "chat_url": reverse("core:chat", args=[p.seller_id]),
                "edit_url": reverse("core:edit_product", args=[p.id]),
                "delete_url": reverse("core:delete_product", args=[p.id]),
            }
            for p in products_page
        ]
        return JsonResponse({"products": items, "has_more": has_more, "next_page": page + 1})
    return render(request, "core/home.html", {
        "products": products_page,
        "market_has_more": has_more,
        "market_next_page": page + 1,
        "page_template": "core/marketplace_content.html",
        "page_styles": "css/marketplace.css",
        "active_page": "marketplace",
    })


@login_required
def create_product(request):
    form = ProductForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        product = form.save(commit=False)
        product.seller = request.user
        product.save()
        messages.success(request, "Your product is now listed in the marketplace.")
        return redirect("core:marketplace")
    return render(request, "core/home.html", {"form": form, "page_template": "core/create_product_content.html", "page_styles": "css/marketplace.css", "active_page": "marketplace"})


@login_required
def edit_product(request, product_id):
    product = get_object_or_404(Product, id=product_id, seller=request.user)
    form = ProductForm(request.POST or None, instance=product)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your product listing has been updated.")
        return redirect("core:marketplace")
    return render(request, "core/home.html", {
        "form": form,
        "product": product,
        "is_edit": True,
        "page_template": "core/create_product_content.html",
        "page_styles": "css/marketplace.css",
        "active_page": "marketplace",
    })


@login_required
@require_http_methods(["POST"])
def delete_product(request, product_id):
    product = get_object_or_404(Product, id=product_id, seller=request.user)
    product.delete()
    messages.success(request, "Your product listing was removed.")
    return redirect("core:marketplace")


@login_required
def saved_posts(request):
    saved_qs = (
        SavedPost.objects.filter(user=request.user, post__is_removed=False)
        .select_related("post__author", "post__shared_post", "post__shared_post__author")
        .prefetch_related("post__likes", "post__comments__author", "post__saved_by")
    )
    posts_list = [_serialize_post(s.post, request.user) for s in saved_qs]
    if request.GET.get("format") == "json":
        return JsonResponse({"posts": posts_list})
    return render(
        request,
        "core/home.html",
        {
            "page_template": "core/saved_posts_content.html",
            "page_styles": "css/saved-posts.css",
            "active_page": "saved",
            "saved_posts": posts_list,
            "saved_posts_json": json.dumps(posts_list),
        },
    )


@login_required
def notifications(request):
    from django.utils.timesince import timesince
    PAGE_SIZE = 15
    page = max(1, int(request.GET.get("page", 1)))
    offset = (page - 1) * PAGE_SIZE

    notifs_qs = (
        Notification.objects.filter(recipient=request.user)
        .select_related("actor", "post")
        .order_by("-created_at")
    )
    total = notifs_qs.count()
    notifs_page = notifs_qs[offset: offset + PAGE_SIZE]

    pending_reqs = {
        fr.from_user_id: fr.id
        for fr in Friend.objects.filter(to_user=request.user, status="pending")
    }
    notif_items = []
    for n in notifs_page:
        actor_profile = _get_profile(n.actor)
        post_img = ""
        if n.post:
            post_img = n.post.image.url if n.post.image else n.post.image_url
        if n.notif_type == "message":
            target_url = reverse("core:chat", args=[n.actor.id])
        elif n.post:
            target_url = reverse("core:home")
        else:
            target_url = reverse("core:profile_user", args=[n.actor.username])
        friend_req_id = pending_reqs.get(n.actor_id) if n.notif_type == "friend_request" else None
        notif_items.append({
            "id": n.id,
            "notif_type": n.notif_type,
            "message": n.message,
            "is_read": n.is_read,
            "time_ago": f"{timesince(n.created_at)} ago",
            "actor_name": n.actor.get_full_name() or n.actor.username,
            "actor_avatar": actor_profile.get_avatar_url(),
            "post_image": post_img,
            "post_is_video": bool(post_img and ((n.post and n.post.post_type == "video") or _is_video_url(post_img))),
            "target_url": target_url,
            "friend_request_id": friend_req_id,
        })
    unread = Notification.objects.filter(recipient=request.user, is_read=False).count()
    has_more = (offset + PAGE_SIZE) < total
    if request.GET.get("format") == "json":
        return JsonResponse({
            "notifications": notif_items,
            "unread_count": unread,
            "has_more": has_more,
            "next_page": page + 1,
        })
    return render(
        request,
        "core/home.html",
        {
            "page_template": "core/notifications_content.html",
            "page_styles": "css/notifications.css",
            "active_page": "notifications",
            "notifications_list": notif_items,
            "notif_has_more": has_more,
            "notif_next_page": page + 1,
        },
    )


@login_required
@require_http_methods(["POST"])
def mark_notification_read(request, notif_id):
    notif = get_object_or_404(Notification, id=notif_id, recipient=request.user)
    if not notif.is_read:
        notif.is_read = True
        notif.save(update_fields=["is_read"])
    unread = Notification.objects.filter(recipient=request.user, is_read=False).count()
    return JsonResponse({"ok": True, "unread_count": unread})


@login_required
@require_http_methods(["POST"])
def mark_all_notifications_read(request):
    Notification.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
    return JsonResponse({"ok": True, "unread_count": 0})


def _get_online_friends_data(user):
    from datetime import timedelta
    from django.utils import timezone
    from authentication.models import MemberProfile

    now = timezone.now()
    MemberProfile.objects.filter(user=user).update(last_seen=now)
    cutoff = now - timedelta(minutes=5)
    friends_list = list(Friend.get_friends(user))
    items = []
    online_count = 0
    for f in friends_list:
        fp = _get_profile(f)
        is_online = bool(fp.last_seen and fp.last_seen >= cutoff)
        if is_online:
            online_count += 1
        items.append({
            "id": f.id,
            "username": f.username,
            "full_name": f.get_full_name() or f.username,
            "department": fp.get_department_display(),
            "avatar_url": fp.get_avatar_url(),
            "is_online": is_online,
            "chat_url": reverse("core:chat", args=[f.id]),
        })
    items.sort(key=lambda x: (not x["is_online"], x["full_name"].lower()))
    return online_count, items


@login_required
@require_http_methods(["GET"])
def notifications_unread_count(request):
    unread = Notification.objects.filter(recipient=request.user, is_read=False).count()
    unread_messages = Message.objects.filter(recipient=request.user, is_read=False).count()
    pending_friends = Friend.objects.filter(to_user=request.user, status="pending").count()
    saved_posts = SavedPost.objects.filter(user=request.user).count()
    online_count, online_friends = _get_online_friends_data(request.user)
    return JsonResponse({
        "unread_count": unread,
        "unread_messages_count": unread_messages,
        "pending_friends_count": pending_friends,
        "saved_posts_count": saved_posts,
        "online_friends_count": online_count,
        "online_friends": online_friends,
    })


def _serialize_product_brief(p):
    if not p:
        return None
    return {
        "id": p.id,
        "title": p.title,
        "price": f"₦{p.price:,.2f}",
        "image_url": p.image_url or "",
        "category": p.get_category_display(),
    }


def _can_chat(user1, user2, product_id=None):
    if user1.id == user2.id:
        return False
    if Friend.are_friends(user1, user2):
        return True
    if Message.objects.filter(
        Q(sender=user1, recipient=user2) | Q(sender=user2, recipient=user1),
        product__isnull=False,
    ).exists():
        return True
    if product_id and str(product_id).isdigit():
        return Product.objects.filter(id=int(product_id)).filter(
            Q(seller=user2) | Q(seller=user1)
        ).exists()
    return False


def _is_video_url(url):
    if not url:
        return False
    clean = url.split("?", 1)[0].lower()
    return clean.endswith((".mp4", ".webm", ".mov", ".m4v", ".ogg"))


def _serialize_message(m, viewer):
    shared_post = None
    if m.shared_post_id:
        sp = m.shared_post
        sp_media = sp.image.url if sp.image else sp.image_url
        shared_post = {
            "id": sp.id,
            "author": sp.author.get_full_name() or sp.author.username,
            "content": sp.content,
            "image_url": sp_media,
            "post_type": sp.post_type,
            "is_video": sp.post_type == "video" or _is_video_url(sp_media),
            "url": reverse("core:post_detail", args=[sp.id]),
        }
    story = None
    if m.story_id:
        story = {
            "id": m.story_id,
            "url": f"{reverse('core:home')}?story={m.story_id}",
        }
    return {
        "id": m.id,
        "sender_id": m.sender_id,
        "content": m.content or "",
        "image_url": m.image.url if m.image else "",
        "voice_url": m.voice_note.url if m.voice_note else "",
        "product": _serialize_product_brief(m.product),
        "shared_post": shared_post,
        "story": story,
        "timestamp": _format_local_time(m.timestamp, "%I:%M %p"),
        "edited": bool(m.edited_at),
        "reaction": m.reaction,
        "reply_to": m.reply_to_id,
        "reply_preview": (m.reply_to.content or ("Photo" if m.reply_to.image else "Voice note"))[:80] if m.reply_to_id else "",
        "is_read": m.is_read,
        "is_me": m.sender_id == viewer.id,
    }


def _build_friends_threads(user, extra_user=None):
    friends_list = list(Friend.get_friends(user))
    seen_ids = {f.id for f in friends_list}

    # Also include non-friends who have an active marketplace inquiry thread
    inquiry_msgs = Message.objects.filter(
        Q(sender=user) | Q(recipient=user),
        product__isnull=False,
    ).select_related("sender", "recipient")
    for im in inquiry_msgs:
        other = im.recipient if im.sender_id == user.id else im.sender
        if other.id not in seen_ids and other.id != user.id:
            seen_ids.add(other.id)
            friends_list.append(other)

    if extra_user and extra_user.id not in seen_ids and extra_user.id != user.id:
        seen_ids.add(extra_user.id)
        friends_list.append(extra_user)

    threads = []
    for f in friends_list:
        fp = _get_profile(f)
        last_msg = Message.objects.filter(
            Q(sender=user, recipient=f) | Q(sender=f, recipient=user)
        ).select_related("product").order_by("-timestamp").first()
        unread = Message.objects.filter(sender=f, recipient=user, is_read=False).count()
        preview = "Tap to start chatting"
        time_label = ""
        sort_ts = f.date_joined.timestamp()
        if last_msg:
            sort_ts = last_msg.timestamp.timestamp()
            time_label = _format_local_time(last_msg.timestamp, "%I:%M %p")
            prefix = "You: " if last_msg.sender_id == user.id else ""
            if last_msg.product and not last_msg.content:
                preview = f"{prefix}🛍️ {last_msg.product.title[:34]}"
            elif last_msg.image and not last_msg.content:
                preview = f"{prefix}📷 Photo"
            elif last_msg.voice_note and not last_msg.content:
                preview = f"{prefix}🎤 Voice note"
            else:
                preview = f"{prefix}{last_msg.content[:42]}"
        threads.append({
            "id": f.id,
            "username": f.username,
            "full_name": f.get_full_name() or f.username,
            "department": fp.get_department_display(),
            "avatar_url": fp.get_avatar_url(),
            "is_online": bool(fp.last_seen and fp.last_seen >= timezone.now() - datetime.timedelta(minutes=5)),
            "preview": preview,
            "time_label": time_label,
            "unread_count": unread,
            "_sort_ts": sort_ts,
        })
    threads.sort(key=lambda t: t["_sort_ts"], reverse=True)
    for t in threads:
        t.pop("_sort_ts", None)
    return threads


@login_required
def messages_inbox(request):
    threads = _build_friends_threads(request.user)
    if request.GET.get("format") == "json":
        return JsonResponse({"threads": threads})

    chat_user = None
    messages_data = []
    friend_param = request.GET.get("friend")
    if friend_param and friend_param.isdigit():
        candidate = User.objects.filter(id=int(friend_param)).first()
        if candidate and Friend.are_friends(request.user, candidate):
            chat_user = candidate
    elif threads:
        chat_user = User.objects.filter(id=threads[0]["id"]).first()

    if chat_user:
        Message.objects.filter(sender=chat_user, recipient=request.user, is_read=False).update(is_read=True)
        Notification.objects.filter(recipient=request.user, actor=chat_user, notif_type="message", is_read=False).update(is_read=True)
        qs = Message.objects.filter(
            Q(sender=request.user, recipient=chat_user) | Q(sender=chat_user, recipient=request.user)
        ).order_by("timestamp")
        messages_data = [_serialize_message(m, request.user) for m in qs]
        for t in threads:
            if t["id"] == chat_user.id:
                t["unread_count"] = 0

    chat_user_info = None
    if chat_user:
        cp = _get_profile(chat_user)
        chat_user_info = {
            "id": chat_user.id,
            "username": chat_user.username,
            "full_name": chat_user.get_full_name() or chat_user.username,
            "department": cp.get_department_display(),
            "avatar_url": cp.get_avatar_url(),
            "is_online": bool(cp.last_seen and cp.last_seen >= timezone.now() - datetime.timedelta(minutes=5)),
        }

    return render(request, "core/home.html", {
        "page_template": "core/messages_content.html",
        "page_styles": "css/messages.css",
        "active_page": "messages",
        "threads": threads,
        "chat_user": chat_user,
        "chat_user_info": chat_user_info,
        "messages_json": json.dumps(messages_data),
    })


DEFAULT_GROUPS = [
    {
        "name": "Computer Science Department",
        "description": "Official group for all CS students. Announcements, resources, and community discussions.",
        "category": "department",
        "privacy": "public",
        "cover_url": "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=800&q=80",
        "cover_gradient": "linear-gradient(135deg,#06351f,#087d38)",
        "icon": "graduation-cap",
    },
    {
        "name": "NACOS Dev Hub",
        "description": "Build projects, share code, review each other's work, and grow as developers together.",
        "category": "tech",
        "privacy": "public",
        "cover_url": "",
        "cover_gradient": "linear-gradient(135deg,#06351f,#0ea84a)",
        "icon": "code-2",
    },
    {
        "name": "Python Study Group",
        "description": "Weekly sessions on Python fundamentals, data structures, and practical mini-projects.",
        "category": "study",
        "privacy": "public",
        "cover_url": "https://images.unsplash.com/photo-1555066931-4365d14bab8c?auto=format&fit=crop&w=800&q=80",
        "cover_gradient": "linear-gradient(135deg,#0f766e,#14b8a6)",
        "icon": "terminal",
    },
    {
        "name": "CyberSec Circle",
        "description": "Ethical hacking, CTF challenges, and cybersecurity discussions. Responsible practice only.",
        "category": "tech",
        "privacy": "private",
        "cover_url": "",
        "cover_gradient": "linear-gradient(135deg,#1e40af,#3b82f6)",
        "icon": "shield",
    },
    {
        "name": "Data Science & IT",
        "description": "Connecting data science and IT students. Share datasets, tools, and project ideas.",
        "category": "department",
        "privacy": "public",
        "cover_url": "",
        "cover_gradient": "linear-gradient(135deg,#7c3aed,#a855f7)",
        "icon": "database",
    },
    {
        "name": "NACOS Freshers Hub",
        "description": "Welcome, new NACOSites! Get settled, ask questions, and find your footing on campus.",
        "category": "social",
        "privacy": "public",
        "cover_url": "https://images.unsplash.com/photo-1529156069898-49953e39b3ac?auto=format&fit=crop&w=800&q=80",
        "cover_gradient": "linear-gradient(135deg,#047857,#34d399)",
        "icon": "sparkles",
    },
    {
        "name": "AI & Machine Learning",
        "description": "Explore ML concepts, share papers, build models, and discuss the future of AI on campus.",
        "category": "tech",
        "privacy": "public",
        "cover_url": "",
        "cover_gradient": "linear-gradient(135deg,#b45309,#f59e0b)",
        "icon": "cpu",
    },
    {
        "name": "NACOS Sports & Esports",
        "description": "Campus football, basketball, FIFA tournaments, and weekend gaming meetups.",
        "category": "sports",
        "privacy": "public",
        "cover_url": "https://images.unsplash.com/photo-1546519638-68e109498ffc?auto=format&fit=crop&w=800&q=80",
        "cover_gradient": "linear-gradient(135deg,#be123c,#fb7185)",
        "icon": "trophy",
    },
]


def _ensure_default_groups():
    if CommunityGroup.objects.exists():
        return
    first_user = User.objects.order_by("id").first()
    for item in DEFAULT_GROUPS:
        g = CommunityGroup.objects.create(creator=first_user, **item)
        if first_user:
            GroupMembership.objects.get_or_create(group=g, user=first_user, defaults={"role": "admin"})


def _serialize_group(g, viewer):
    memberships = list(g.memberships.select_related("user"))
    is_joined = any(m.user_id == viewer.id for m in memberships)
    avatars = []
    for m in memberships[:3]:
        avatars.append({
            "name": m.user.get_full_name() or m.user.username,
            "avatar": _get_profile(m.user).get_avatar_url(),
        })
    return {
        "id": g.id,
        "name": g.name,
        "description": g.description,
        "category": g.category,
        "category_label": g.get_category_display(),
        "privacy": g.privacy,
        "privacy_label": g.get_privacy_display(),
        "cover_url": g.get_cover_url(),
        "cover_gradient": g.cover_gradient,
        "icon": g.icon,
        "member_count": len(memberships),
        "post_count": g.feed_posts.count(),
        "is_joined": is_joined,
        "avatars": avatars,
        "creator_name": (g.creator.get_full_name() or g.creator.username) if g.creator else "NACOS Admin",
    }


def _serialize_group_post(gp):
    return {
        "id": gp.id,
        "author_name": gp.author.get_full_name() or gp.author.username,
        "author_username": gp.author.username,
        "author_avatar": _get_profile(gp.author).get_avatar_url(),
        "content": gp.content,
        "image_url": gp.image.url if gp.image else "",
        "created_at": _format_local_time(gp.created_at, "%b %d, %Y · %I:%M %p"),
    }


@login_required
def groups(request):
    _ensure_default_groups()
    PAGE_SIZE = 12
    page = max(1, int(request.GET.get("page", 1)))
    offset = (page - 1) * PAGE_SIZE
    all_groups_qs = CommunityGroup.objects.prefetch_related("memberships__user", "posts").all()
    total = all_groups_qs.count()
    has_more = (offset + PAGE_SIZE) < total
    groups_page = list(all_groups_qs[offset: offset + PAGE_SIZE])
    serialized = [_serialize_group(g, request.user) for g in groups_page]
    if request.GET.get("format") == "json":
        return JsonResponse({"groups": serialized, "has_more": has_more, "next_page": page + 1})
    # For the initial page load give all groups so the JS can show "my groups" strip
    all_groups = list(all_groups_qs)
    all_serialized = [_serialize_group(g, request.user) for g in all_groups]
    my_groups = [g for g in all_serialized if g["is_joined"]]
    return render(
        request,
        "core/home.html",
        {
            "page_template": "core/groups_content.html",
            "page_styles": "css/groups.css",
            "active_page": "groups",
            "groups_json": json.dumps(all_serialized[:PAGE_SIZE]),
            "groups_has_more": has_more,
            "my_groups_count": len(my_groups),
            "total_groups_count": total,
        },
    )


@login_required
@require_http_methods(["POST"])
def create_group(request):
    name = (request.POST.get("name") or "").strip()
    description = (request.POST.get("description") or "").strip()
    category = (request.POST.get("category") or "tech").strip()
    privacy = (request.POST.get("privacy") or "public").strip()
    cover_gradient = (request.POST.get("cover_gradient") or "linear-gradient(135deg,#06351f,#0ea84a)").strip()
    cover_image = request.FILES.get("cover_image")

    if not name:
        return JsonResponse({"error": "Group name is required."}, status=400)
    valid_cats = {c[0] for c in CommunityGroup.CATEGORIES}
    if category not in valid_cats:
        category = "tech"
    if privacy not in {"public", "private"}:
        privacy = "public"

    g = CommunityGroup.objects.create(
        name=name[:100],
        description=description[:600],
        category=category,
        privacy=privacy,
        cover_image=cover_image,
        cover_gradient=cover_gradient,
        creator=request.user,
    )
    GroupMembership.objects.create(group=g, user=request.user, role="admin")
    return JsonResponse({"ok": True, "group": _serialize_group(g, request.user)}, status=201)


@login_required
@require_http_methods(["POST"])
def toggle_group_join(request, group_id):
    g = get_object_or_404(CommunityGroup, id=group_id)
    membership = GroupMembership.objects.filter(group=g, user=request.user).first()
    if membership:
        membership.delete()
        joined = False
    else:
        GroupMembership.objects.create(group=g, user=request.user, role="member")
        joined = True
    return JsonResponse({
        "ok": True,
        "joined": joined,
        "group": _serialize_group(g, request.user),
    })


@login_required
@require_http_methods(["GET"])
def group_detail(request, group_id):
    g = get_object_or_404(CommunityGroup.objects.prefetch_related("memberships__user"), id=group_id)
    group_data = _serialize_group(g, request.user)
    members = [
        {
            "id": m.user_id,
            "name": m.user.get_full_name() or m.user.username,
            "username": m.user.username,
            "avatar": _get_profile(m.user).get_avatar_url(),
            "role": m.role,
        }
        for m in g.memberships.select_related("user").all()[:30]
    ]
    posts = [
        _serialize_post(p, request.user)
        for p in g.feed_posts.select_related("author", "shared_post", "shared_post__author").prefetch_related(
            "likes", "comments__author", "comments__parent__author", "comments__likes", "saved_by"
        )[:40]
    ]
    if request.GET.get("format") == "json" or request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse({
            "group": group_data,
            "members": members,
            "posts": posts,
        })
    return render(
        request,
        "core/home.html",
        {
            "page_template": "core/group_detail_content.html",
            "page_styles": "css/groups.css",
            "active_page": "groups",
            "group": group_data,
            "members": members,
            "posts_json": json.dumps(posts),
        },
    )


@login_required
@require_http_methods(["POST"])
def create_group_post(request, group_id):
    g = get_object_or_404(CommunityGroup, id=group_id)
    if not GroupMembership.objects.filter(group=g, user=request.user).exists():
        return JsonResponse({"error": "Join this group first to post."}, status=403)
    content = (request.POST.get("content") or "").strip()
    image = request.FILES.get("image")
    if not content and not image:
        return JsonResponse({"error": "Write something or attach an image."}, status=400)
    post = Post.objects.create(
        author=request.user,
        group=g,
        content=content[:2000],
        image=image,
        post_type="photo" if image else "text",
        audience="public",
    )
    return JsonResponse({"ok": True, "post": _serialize_post(post, request.user)}, status=201)


@login_required
def events(request):
    return render(request, "core/home.html", {"page_template": "core/events_content.html", "page_styles": "css/events.css", "active_page": "events"})


@login_required
@require_http_methods(["GET", "POST"])
def elibrary(request):
    error = ""
    if request.method == "POST":
        title = (request.POST.get("title") or "").strip()
        external_url = (request.POST.get("external_url") or "").strip()
        uploaded_file = request.FILES.get("file")
        if not title:
            error = "A title is required."
        elif not uploaded_file and not external_url:
            error = "Upload a file or provide an external link."
        else:
            resource_type = (request.POST.get("resource_type") or "other").strip()
            valid_types = {choice[0] for choice in LibraryResource.RESOURCE_TYPES}
            if resource_type not in valid_types:
                resource_type = "other"
            LibraryResource.objects.create(
                uploader=request.user,
                title=title[:180],
                description=(request.POST.get("description") or "").strip()[:1000],
                category=(request.POST.get("category") or "").strip()[:80],
                author=(request.POST.get("author") or "").strip()[:120],
                resource_type=resource_type,
                file=uploaded_file,
                external_url=external_url,
            )
            return redirect("core:elibrary")

    resources = LibraryResource.objects.filter(is_removed=False).select_related("uploader").all()
    query = (request.GET.get("q") or "").strip()
    category = (request.GET.get("category") or "").strip()
    if query:
        resources = resources.filter(Q(title__icontains=query) | Q(description__icontains=query) | Q(author__icontains=query))
    if category:
        resources = resources.filter(category__iexact=category)
    categories = (
        LibraryResource.objects.filter(is_removed=False).exclude(category="")
        .values_list("category", flat=True)
        .distinct()
        .order_by("category")
    )
    PAGE_SIZE = 12
    page = max(1, int(request.GET.get("page", 1)))
    offset = (page - 1) * PAGE_SIZE
    total = resources.count()
    has_more = (offset + PAGE_SIZE) < total
    resources_page = resources[offset: offset + PAGE_SIZE]

    if request.GET.get("format") == "json":
        items = [
            {
                "id": r.id,
                "title": r.title,
                "description": r.description[:110] if r.description else "",
                "category": r.category,
                "author": r.author,
                "resource_type": r.resource_type,
                "resource_type_display": r.get_resource_type_display(),
                "downloads": r.downloads,
                "open_url": reverse("core:open_library_resource", args=[r.id]),
            }
            for r in resources_page
        ]
        return JsonResponse({"resources": items, "has_more": has_more, "next_page": page + 1})

    return render(
        request,
        "core/home.html",
        {
            "page_template": "core/elibrary_content.html",
            "page_styles": "css/elibrary.css",
            "active_page": "elibrary",
            "library_resources": resources_page,
            "library_categories": categories,
            "elibrary_error": error,
            "elib_has_more": has_more,
            "elib_next_page": page + 1,
        },
    )


@login_required
def open_library_resource(request, resource_id):
    resource = get_object_or_404(LibraryResource, id=resource_id)
    resource.downloads += 1
    resource.save(update_fields=["downloads"])
    if resource.external_url:
        return redirect(resource.external_url)
    if not resource.file:
        return redirect("core:elibrary")
    return redirect(resource.file.url)


@login_required
@require_http_methods(["GET", "POST"])
def ai_project_writer(request):
    session_key = "ai_project_writer_state"
    state = request.session.get(session_key) or {}
    error = ""
    action = request.POST.get("action", "start") if request.method == "POST" else "view"

    if action == "chat":
        message = (request.POST.get("message") or "").strip()
        if not message:
            error = "Enter a question or correction request."
        elif not state:
            error = "Generate a project before using the AI assistant."
        elif not settings.GROQ_API_KEY:
            error = "GROQ_API_KEY has not been configured."
        else:
            try:
                from groq import Groq
                client = Groq(api_key=settings.GROQ_API_KEY)
                project_excerpt = "\n\n".join(state.get("chunks", []))[-14000:]
                response = client.chat.completions.create(
                    model=settings.GROQ_MODEL,
                    messages=[
                        {"role": "system", "content": "You are an academic project editor. Give specific, usable corrections and revised wording. Do not invent sources or findings. Do not use Markdown asterisks or markdown separator symbols."},
                        {"role": "user", "content": f"Project topic: {state.get('topic', '')}\n\nCurrent project excerpt:\n{project_excerpt}\n\nRequest: {message}"},
                    ],
                    temperature=0.3,
                    max_tokens=3500,
                )
                reply = response.choices[0].message.content or ""
                chat = state.setdefault("chat", [])
                chat.append({"role": "user", "content": message})
                chat.append({"role": "assistant", "content": reply})
                state["chat"] = chat[-20:]
                request.session[session_key] = state
                if not reply:
                    error = "The AI returned an empty response."
            except Exception as exc:
                error = f"AI assistant request failed: {exc}"

    if action in {"start", "next"}:
        if action == "start":
            topic = (request.POST.get("topic") or "").strip()
            department = (request.POST.get("department") or "").strip()
            course = (request.POST.get("course") or "").strip()
            try:
                pages = int(request.POST.get("pages", 20))
            except (TypeError, ValueError):
                pages = 20
            pages = max(5, min(pages, 100))
            stage_count = max(1, (pages + 4) // 5)  # 5 content pages per stage
            state = {
                "topic": topic,
                "department": department,
                "course": course,
                "pages": pages,
                "stage_count": stage_count,
                "stage": 0,
                "chunks": [],
                "chat": [],
            }
        else:
            topic = state.get("topic", "")
            department = state.get("department", "")
            course = state.get("course", "")
            pages = state.get("pages", 20)

        if not state.get("topic"):
            error = "Enter a project topic."
        elif not settings.GROQ_API_KEY:
            error = "AI Project Writer is unavailable because GROQ_API_KEY has not been configured."
        elif state.get("stage", 0) >= state.get("stage_count", 1):
            error = "This project has already been generated."
        else:
            try:
                from groq import Groq
                stage = state["stage"]
                stage_count = state["stage_count"]
                remaining = pages - sum(state.get("chunk_pages", []))
                chunk_pages = min(5, remaining)  # 5 pages × 550 words = 2750 words, comfortably within token limit
                if stage_count <= 5:
                    section_map = [
                        "Title pages, Abstract and Chapter One: Introduction",
                        "Chapter Two: Literature Review",
                        "Chapter Three: Methodology",
                        "Chapter Four: Results and Discussion",
                        "Chapter Five: Conclusion, References, Appendix A (Source Code Summary) and Appendix B (System Output Screens)",
                    ]
                else:
                    section_map = [
                        "Title pages and Abstract",
                        "Chapter One: Introduction",
                        "Chapter Two: Literature Review",
                        "Chapter Two: Literature Review (continued)",
                        "Chapter Three: Methodology",
                        "Chapter Three: Methodology (continued)",
                        "Chapter Four: Results and Discussion",
                        "Chapter Four: Results and Discussion (continued)",
                        "Chapter Five: Conclusion and Recommendations",
                        "References, Appendix A (Source Code Summary) and Appendix B (System Output Screens)",
                    ]
                section = section_map[min(stage, len(section_map) - 1)]
                prior_context = "\n\n".join(state.get("chunks", []))[-10000:]
                prompt = (
                    f"Write stage {stage + 1} of {stage_count} for an academic project titled: {state['topic']}.\n"
                    f"This stage covers {section} of a {pages}-page project.\n"
                    f"Target length: {chunk_pages} pages ({chunk_pages * 550} words minimum). "
                    f"Each printed page holds approximately 550 words — you must write enough to fill every page completely. "
                    f"Do not start a new subsection heading on a fresh page until the current page has at least 500 words of body text. "
                    f"Write dense, thorough academic prose; replace short bullet summaries with full explanatory paragraphs wherever possible.\n"
                    f"Department: {state.get('department') or 'Not specified'}; "
                    f"course: {state.get('course') or 'Not specified'}.\n"
                    "STRICT FORMATTING RULES — follow every rule exactly:\n"
                    "- Every section and subsection MUST start with its own heading line using # marks (e.g. ## ABSTRACT, ## CHAPTER ONE, ### 1.1 Background).\n"
                    "- The Abstract section MUST begin with the heading line: ## ABSTRACT\n"
                    "- Chapter headings must use format: ## CHAPTER ONE: INTRODUCTION (all caps, numbered).\n"
                    "- Subsection headings must use format: ### 1.1 Title of Subsection\n"
                    "- Never omit a heading. Never start writing body text without its section heading above it.\n"
                    "TABLE RULES — mandatory:\n"
                    "- Include at least one pipe-separated Markdown table per chapter wherever data, comparisons, features, specifications, or results appear.\n"
                    "- Typical tables: comparison of existing systems (Chapter Two), system requirements table (Chapter Three), "
                    "test cases and results table (Chapter Four), tools and technologies used.\n"
                    "- Tables must have a header row, a separator row (---|---|---), and at least three data rows.\n"
                    "APPENDIX B RULES (apply only when writing the Appendix section):\n"
                    "- Appendix B must be titled: ### APPENDIX B: SYSTEM OUTPUT SCREENS\n"
                    "- For each major screen of the system (e.g. Login Page, Dashboard, Registration Form, Main Interface, Report Screen), "
                    "provide: (1) a one-paragraph description of what the screen does and what the user sees, "
                    "and (2) an ASCII wireframe diagram of the screen layout inside a fenced code block (``` ... ```).\n"
                    "- ASCII diagrams must use box-drawing characters (+, -, |) to show the page layout, navigation bar, form fields, buttons, and data areas.\n"
                    "- Include at least 5 different screens in Appendix B.\n"
                    "Continue coherently from the prior project text. Do not repeat earlier sections. "
                    "Use formal academic language. "
                    "Do not invent authors, publications, statistics or findings. "
                    "Do not use asterisks for headings or emphasis.\n\n"
                    f"Prior text (for continuity):\n{prior_context}"
                )
                client = Groq(api_key=settings.GROQ_API_KEY)
                response = client.chat.completions.create(
                    model=settings.GROQ_MODEL,
                    messages=[
                        {"role": "system", "content": (
                            "You are an academic project writing assistant. Produce the assigned section only, with deep academic coverage. "
                            "Every section and subsection must begin with its own Markdown heading (## or ###). "
                            "The Abstract must be headed ## ABSTRACT. Chapter headings must follow the format ## CHAPTER ONE: INTRODUCTION. "
                            "Never write body text without its heading. "
                            "TABLES: include at least one pipe-separated Markdown table per chapter wherever comparisons, data, features, specifications, or results appear. "
                            "APPENDIX B: when writing appendices, Appendix B must be titled ### APPENDIX B: SYSTEM OUTPUT SCREENS and must contain "
                            "at least 5 major system screens, each with a descriptive paragraph and an ASCII wireframe diagram in a fenced code block. "
                            "Never fabricate sources or findings."
                        )},
                        {"role": "user", "content": prompt},
                    ],
                    temperature=0.35,
                    max_tokens=9000,
                )
                chunk = response.choices[0].message.content or ""
                if not chunk:
                    error = "The AI returned an empty stage."
                else:
                    # If this is the first stage and the abstract heading is missing, insert it.
                    # The AI sometimes writes abstract body text without the ## ABSTRACT heading.
                    if stage == 0:
                        has_abstract_heading = bool(re.search(r"(?i)^#{1,3}\s*ABSTRACT", chunk, re.MULTILINE))
                        if not has_abstract_heading:
                            # Insert ## ABSTRACT before the first paragraph that looks like an abstract
                            # (i.e. the first non-heading paragraph after any "ABSTRACT" keyword line)
                            abstract_keyword = re.search(r"(?im)^(ABSTRACT\s*[\n\r])", chunk)
                            if abstract_keyword:
                                chunk = chunk[:abstract_keyword.start()] + "## ABSTRACT\n\n" + chunk[abstract_keyword.end():]
                            else:
                                # No keyword at all — prepend the heading before the first paragraph
                                first_para = re.search(r"(?m)^[^#\n].{40,}", chunk)
                                if first_para:
                                    chunk = chunk[:first_para.start()] + "## ABSTRACT\n\n" + chunk[first_para.start():]
                    state.setdefault("chunks", []).append(chunk)
                    state.setdefault("chunk_pages", []).append(chunk_pages)
                    state["stage"] = stage + 1
                    request.session[session_key] = state
            except Exception as exc:
                error = f"Project generation failed: {exc}"

    topic = state.get("topic", "")
    department = state.get("department", "")
    course = state.get("course", "")
    pages = state.get("pages", 20)
    generated_project = "\n\n".join(state.get("chunks", []))
    # Count actual words produced so the progress bar reflects reality
    _raw = re.sub(r"<[^>]+>", " ", generated_project)
    generated_pages = max(sum(state.get("chunk_pages", [])), len(re.findall(r"\S+", _raw)) // 550)
    blocks = _academic_document_blocks(generated_project)
    requested_print_pages = pages if pages >= 5 else 5
    toc_pages = _table_of_contents_html(_extract_academic_headings(generated_project))
    print_pages = [_title_page_html(topic, department, course)] + toc_pages
    content_page_count = max(1, requested_print_pages - len(print_pages))
    content_pages = _paginate_academic_blocks(blocks, content_page_count)
    print_pages.extend(content_pages)
    # Drop trailing blank pages — empty pages add no value and look wrong when printed
    while print_pages and not print_pages[-1].strip():
        print_pages.pop()
    print_pages = print_pages[:requested_print_pages]
    generated_project_html = "".join(blocks)
    return render(
        request,
        "core/home.html",
        {
            "page_template": "core/ai_project_writer_content.html",
            "page_styles": "css/ai-project-writer.css",
            "active_page": "ai_project_writer",
            "generated_project": generated_project,
            "generated_project_html": generated_project_html,
            "ai_print_pages": print_pages,
            "ai_requested_pages": requested_print_pages,
            "ai_generated_pages": generated_pages,
            "ai_current_stage": state.get("stage", 0),
            "ai_stage_count": state.get("stage_count", 0),
            "ai_chat": state.get("chat", []),
            "ai_writer_error": error,
            "ai_writer_topic": topic,
            "ai_writer_department": department,
            "ai_writer_course": course,
            "ai_writer_pages": pages,
        },
    )


@login_required
def settings_page(request):
    from django.contrib.auth import update_session_auth_hash
    from authentication.models import MemberProfile

    profile_obj = _get_profile(request.user)
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "account":
            request.user.first_name = (request.POST.get("first_name") or "").strip()[:150]
            request.user.last_name = (request.POST.get("last_name") or "").strip()[:150]
            email = (request.POST.get("email") or "").strip()
            if email:
                request.user.email = email
            request.user.save()
            dept = (request.POST.get("department") or "").strip()
            valid_depts = {c[0] for c in MemberProfile.DEPARTMENTS}
            if dept in valid_depts:
                profile_obj.department = dept
            profile_obj.bio = (request.POST.get("bio") or "").strip()[:300]
            profile_obj.save()
            messages.success(request, "Account settings saved.")
            return redirect("core:settings")
        elif action == "password":
            cur_pw = request.POST.get("current_password") or ""
            new_pw = request.POST.get("new_password") or ""
            confirm_pw = request.POST.get("confirm_password") or ""
            if not request.user.check_password(cur_pw):
                messages.error(request, "Current password is incorrect.")
            elif len(new_pw) < 6:
                messages.error(request, "New password must be at least 6 characters.")
            elif new_pw != confirm_pw:
                messages.error(request, "New passwords do not match.")
            else:
                request.user.set_password(new_pw)
                request.user.save()
                update_session_auth_hash(request, request.user)
                messages.success(request, "Password updated successfully.")
            return redirect("core:settings")

    return render(
        request,
        "core/home.html",
        {
            "page_template": "core/settings_content.html",
            "page_styles": "css/settings_help.css",
            "active_page": "settings",
            "profile_obj": profile_obj,
            "departments": MemberProfile.DEPARTMENTS,
        },
    )


@login_required
def help_support(request):
    from administration.models import SupportTicket

    if request.method == "POST":
        subject = (request.POST.get("subject") or "").strip()[:200]
        details = (request.POST.get("details") or "").strip()[:3000]
        if subject and details:
            SupportTicket.objects.create(
                user=request.user,
                subject=subject,
                details=details,
            )
            messages.success(request, "Your support request has been submitted. Our NACOS support team will respond soon.")
            return redirect("core:help_support")
        messages.error(request, "Please fill in both subject and message.")
    return render(
        request,
        "core/home.html",
        {
            "page_template": "core/help_content.html",
            "page_styles": "css/settings_help.css",
            "active_page": "help",
        },
    )


@login_required
def profile(request, username=None):
    import datetime
    from django.contrib.auth.models import User as AuthUser
    from django.utils import timezone
    from authentication.models import MemberProfile, Story

    if username:
        profile_user = get_object_or_404(AuthUser, username=username)
    else:
        profile_user = request.user
    profile_obj = _get_profile(profile_user)
    is_own_profile = (profile_user == request.user)

    # Friendship status when viewing another user's profile
    friend_status = "self"
    pending_request_id = None
    if not is_own_profile:
        rel = Friend.get_relationship(request.user, profile_user)
        if rel:
            if rel.status == "accepted":
                friend_status = "accepted"
            elif rel.status == "pending":
                if rel.from_user_id == request.user.id:
                    friend_status = "pending_sent"
                else:
                    friend_status = "pending_received"
                    pending_request_id = rel.id
        else:
            friend_status = "none"

    friends_list = Friend.get_friends(profile_user)
    viewer_friend_ids = {f.id for f in Friend.get_friends(request.user)}
    friends_data = []
    for f in friends_list:
        fp = _get_profile(f)
        friends_data.append({
            "id": f.id,
            "username": f.username,
            "full_name": f.get_full_name() or f.username,
            "department": fp.get_department_display(),
            "avatar_url": fp.get_avatar_url(),
            "is_viewer_friend": f.id in viewer_friend_ids or f.id == request.user.id,
        })

    # Members can view all profile posts except posts marked "Only me" or removed by moderation.
    posts_qs = Post.objects.filter(author=profile_user, is_removed=False).select_related("author").prefetch_related("likes", "comments__author")
    if not is_own_profile:
        posts_qs = posts_qs.exclude(audience="only_me")
    posts_list = [_serialize_post(p, request.user) for p in posts_qs]

    # Active 24h stories for profile_user
    cutoff = timezone.now() - datetime.timedelta(hours=24)
    stories_qs = Story.objects.filter(author=profile_user, created_at__gte=cutoff).order_by("-created_at")
    # Stories are available to every signed-in NACOS Connect member for 24 hours.
    can_view_stories = True
    stories_list = (
        [
            {
                "id": s.id,
                "image_url": s.image.url if s.image else s.image_url,
                "caption": s.caption,
                "created_at": _format_local_time(s.created_at, "%H:%M"),
            }
            for s in stories_qs
        ]
        if can_view_stories
        else []
    )
    user_story_group = (
        {
            "author_id": profile_user.id,
            "author_name": profile_user.get_full_name() or profile_user.username,
            "author_avatar": stories_list[0]["image_url"] if stories_list else profile_obj.get_avatar_url(),
            "is_me": profile_user.id == request.user.id,
            "stories": stories_list,
        }
        if stories_list
        else None
    )

    # Real photos uploaded by profile_user (posts, stories, avatar, cover)
    user_photos = []
    seen_urls = set()
    def _add_photo(url, label):
        if url and url not in seen_urls:
            seen_urls.add(url)
            user_photos.append({"url": url, "label": label})

    for p in posts_list:
        if p.get("post_type") == "video" or _is_video_url(p.get("image_url")):
            continue
        _add_photo(p["image_url"], p["content"][:80] or "Post photo")
    for s in stories_list:
        if _is_video_url(s.get("image_url")):
            continue
        _add_photo(s["image_url"], s["caption"] or "Story photo")
    _add_photo(profile_obj.get_avatar_url(), "Profile photo")
    _add_photo(profile_obj.get_cover_url(), "Cover photo")

    return render(request, "core/home.html", {
        "page_template": "core/profile_content.html",
        "page_styles": "css/profile.css",
        "active_page": "profile",
        "profile_user": profile_user,
        "profile": profile_obj,
        "is_own_profile": is_own_profile,
        "friend_status": friend_status,
        "pending_request_id": pending_request_id,
        "post_count": len(posts_list),
        "posts_json": json.dumps(posts_list),
        "friends_count": len(friends_data),
        "friends_preview": friends_data[:9],
        "friends_all": friends_data,
        "user_photos": user_photos,
        "user_stories_json": json.dumps(user_story_group),
        "has_active_stories": bool(stories_list),
        "departments": MemberProfile.DEPARTMENTS,
    })


@login_required
@require_http_methods(["POST"])
def update_profile(request):
    from authentication.models import MemberProfile
    profile = _get_profile(request.user)
    user    = request.user

    # Handle multipart file uploads (avatar / cover)
    if request.content_type and "multipart" in request.content_type:
        if "avatar" in request.FILES:
            upload = request.FILES["avatar"]
            if upload.size > 5 * 1024 * 1024:
                return JsonResponse({"error": "Profile photo must be 5 MB or smaller."}, status=400)
            if not (upload.content_type or "").startswith("image/"):
                return JsonResponse({"error": "Please choose a valid image file."}, status=400)
            if profile.avatar:
                profile.avatar.delete(save=False)
            profile.avatar = upload
            profile.avatar_url = ""
            profile.save()
            return JsonResponse({
                "ok": True,
                "avatar_url": profile.get_avatar_url(),
            })
        if "cover" in request.FILES:
            upload = request.FILES["cover"]
            if upload.size > 5 * 1024 * 1024:
                return JsonResponse({"error": "Cover photo must be 5 MB or smaller."}, status=400)
            if not (upload.content_type or "").startswith("image/"):
                return JsonResponse({"error": "Please choose a valid image file."}, status=400)
            if profile.cover:
                profile.cover.delete(save=False)
            profile.cover = upload
            profile.cover_url = ""
            profile.save()
            return JsonResponse({
                "ok": True,
                "cover_url": profile.get_cover_url(),
            })
        return JsonResponse({"error": "No file found in request"}, status=400)

    # JSON payload (text fields + URL / remove actions)
    try:
        data = json.loads(request.body)
    except Exception:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    if data.get("remove_avatar"):
        if profile.avatar:
            profile.avatar.delete(save=False)
        profile.avatar = None
        profile.avatar_url = ""
    if data.get("remove_cover"):
        if profile.cover:
            profile.cover.delete(save=False)
        profile.cover = None
        profile.cover_url = ""

    if "first_name" in data:
        user.first_name = data["first_name"].strip()[:150]
    if "last_name" in data:
        user.last_name = data["last_name"].strip()[:150]
    if "email" in data:
        user.email = data["email"].strip()[:254]
    if "middle_name" in data:
        profile.middle_name = data["middle_name"].strip()[:150]
    if "department" in data and data["department"] in dict(MemberProfile.DEPARTMENTS):
        profile.department = data["department"]
    if "bio" in data:
        profile.bio = data["bio"].strip()[:300]
    if "avatar_url" in data:
        if profile.avatar:
            profile.avatar.delete(save=False)
            profile.avatar = None
        profile.avatar_url = data["avatar_url"].strip()[:200]
    if "cover_url" in data:
        if profile.cover:
            profile.cover.delete(save=False)
            profile.cover = None
        profile.cover_url = data["cover_url"].strip()[:200]

    user.save()
    profile.save()
    return JsonResponse({
        "ok": True,
        "full_name": user.get_full_name() or user.username,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "middle_name": profile.middle_name,
        "email": user.email,
        "department": profile.department,
        "department_display": profile.get_department_display(),
        "bio": profile.bio,
        "avatar_url": profile.get_avatar_url(),
        "cover_url": profile.get_cover_url(),
    })


@login_required
def friends(request):
    from django.utils.timesince import timesince

    friends_list = list(Friend.get_friends(request.user))
    pending_received = list(Friend.get_pending_received(request.user))
    pending_sent = list(Friend.get_pending_sent(request.user))

    if request.GET.get("format") == "json":
        return JsonResponse({
            "friends": [
                {
                    "id": f.id,
                    "username": f.username,
                    "full_name": f.get_full_name() or f.username,
                    "department": _get_profile(f).get_department_display(),
                    "avatar_url": _get_profile(f).get_avatar_url(),
                    "chat_url": reverse("core:chat", args=[f.id]),
                }
                for f in friends_list
            ],
            "pending_received": [
                {
                    "id": r.id,
                    "from_id": r.from_user_id,
                    "username": r.from_user.username,
                    "full_name": r.from_user.get_full_name() or r.from_user.username,
                    "department": _get_profile(r.from_user).get_department_display(),
                    "avatar_url": _get_profile(r.from_user).get_avatar_url(),
                    "time_ago": f"{timesince(r.created_at)} ago",
                }
                for r in pending_received
            ],
            "pending_sent": [
                {
                    "id": r.id,
                    "to_id": r.to_user_id,
                    "username": r.to_user.username,
                    "full_name": r.to_user.get_full_name() or r.to_user.username,
                    "department": _get_profile(r.to_user).get_department_display(),
                    "avatar_url": _get_profile(r.to_user).get_avatar_url(),
                }
                for r in pending_sent
            ],
        })

    all_users = User.objects.exclude(id=request.user.id).exclude(
        id__in=[f.id for f in friends_list]
    ).select_related("profile")[:20]

    # Build a simple set of user IDs that already have a relationship
    related_ids = set()
    for rel in Friend.objects.filter(
        Q(from_user=request.user) | Q(to_user=request.user)
    ):
        other = rel.to_user if rel.from_user == request.user else rel.from_user
        related_ids.add(other.id)

    return render(request, "core/home.html", {
        "page_template": "core/friends_content.html",
        "page_styles": "css/friends.css",
        "active_page": "friends",
        "friends_list": friends_list,
        "pending_received": pending_received,
        "pending_sent": pending_sent,
        "all_users": all_users,
        "related_ids": related_ids,
        "user_relationships": {},
    })


@login_required
@require_http_methods(["GET"])
def friends_json(request):
    """Return JSON list of accepted friends for share/mention pickers."""
    friends_list = Friend.get_friends(request.user)
    data = []
    for f in friends_list:
        fp = _get_profile(f)
        data.append({
            "id": f.id,
            "username": f.username,
            "full_name": f.get_full_name() or f.username,
            "department": fp.get_department_display(),
            "avatar_url": fp.get_avatar_url(),
        })
    return JsonResponse({"friends": data})


@login_required
@require_http_methods(["POST"])
def send_friend_request(request, user_id):
    to_user = get_object_or_404(User, id=user_id)
    if to_user == request.user:
        return JsonResponse({"error": "Cannot send request to yourself"}, status=400)

    existing = Friend.get_relationship(request.user, to_user)
    if existing:
        if existing.status == "accepted":
            return JsonResponse({"error": "Already friends"}, status=400)
        if existing.status == "pending":
            if existing.from_user == request.user:
                return JsonResponse({"error": "Request already sent"}, status=400)
            existing.status = "accepted"
            existing.save()
            return JsonResponse({"status": "accepted", "message": "You are now friends!"})

    Friend.objects.create(from_user=request.user, to_user=to_user, status="pending")
    actor_name = request.user.get_full_name() or request.user.username
    _create_notification(
        to_user,
        request.user,
        "friend_request",
        f"{actor_name} sent you a friend request.",
    )
    return JsonResponse({"status": "pending", "message": "Friend request sent!"})


@login_required
@require_http_methods(["POST"])
def accept_friend_request(request, request_id):
    friend_req = get_object_or_404(Friend, id=request_id, to_user=request.user, status="pending")
    friend_req.status = "accepted"
    friend_req.save()
    actor_name = request.user.get_full_name() or request.user.username
    _create_notification(
        friend_req.from_user,
        request.user,
        "friend_accept",
        f"{actor_name} accepted your friend request.",
    )
    return JsonResponse({"status": "accepted", "message": "Friend request accepted!"})


@login_required
@require_http_methods(["POST"])
def reject_friend_request(request, request_id):
    friend_req = get_object_or_404(Friend, id=request_id, to_user=request.user, status="pending")
    friend_req.status = "rejected"
    friend_req.save()
    return JsonResponse({"status": "rejected", "message": "Friend request rejected."})


@login_required
@require_http_methods(["POST"])
def remove_friend(request, user_id):
    to_user = get_object_or_404(User, id=user_id)
    rel = Friend.get_relationship(request.user, to_user)
    if rel and rel.status == "accepted":
        rel.delete()
        return JsonResponse({"status": "removed", "message": "Friend removed."})
    return JsonResponse({"error": "Not friends"}, status=400)


@login_required
def chat(request, user_id):
    other_user = get_object_or_404(User, id=user_id)
    product_param = request.GET.get("product")
    if not _can_chat(request.user, other_user, product_id=product_param):
        messages.error(request, "You can only chat with friends you have added.")
        return redirect("core:friends")

    inquiry_product = None
    if product_param and str(product_param).isdigit():
        p_obj = Product.objects.filter(id=int(product_param), seller=other_user).first()
        if p_obj:
            inquiry_product = _serialize_product_brief(p_obj)

    Message.objects.filter(sender=other_user, recipient=request.user, is_read=False).update(is_read=True)
    Notification.objects.filter(recipient=request.user, actor=other_user, notif_type="message", is_read=False).update(is_read=True)

    threads = _build_friends_threads(request.user, extra_user=other_user)
    messages_qs = Message.objects.filter(
        Q(sender=request.user, recipient=other_user) | Q(sender=other_user, recipient=request.user)
    ).select_related("product").order_by("timestamp")
    messages_data = [_serialize_message(m, request.user) for m in messages_qs]

    cp = _get_profile(other_user)
    chat_user_info = {
        "id": other_user.id,
        "username": other_user.username,
        "full_name": other_user.get_full_name() or other_user.username,
        "department": cp.get_department_display(),
        "avatar_url": cp.get_avatar_url(),
        "is_online": bool(cp.last_seen and cp.last_seen >= timezone.now() - datetime.timedelta(minutes=5)),
    }

    return render(request, "core/home.html", {
        "page_template": "core/messages_content.html",
        "page_styles": "css/messages.css",
        "active_page": "messages",
        "threads": threads,
        "chat_user": other_user,
        "chat_user_info": chat_user_info,
        "messages_json": json.dumps(messages_data),
        "inquiry_product_json": json.dumps(inquiry_product),
    })


@login_required
@require_http_methods(["GET"])
def get_messages(request, user_id):
    other_user = get_object_or_404(User, id=user_id)
    if not _can_chat(request.user, other_user):
        return JsonResponse({"error": "You can only chat with friends."}, status=403)

    current_profile = _get_profile(request.user)
    current_profile.last_seen = timezone.now()
    current_profile.save(update_fields=["last_seen"])
    Message.objects.filter(sender=other_user, recipient=request.user, is_read=False).update(is_read=True)
    Notification.objects.filter(recipient=request.user, actor=other_user, notif_type="message", is_read=False).update(is_read=True)

    messages_qs = Message.objects.filter(
        Q(sender=request.user, recipient=other_user) | Q(sender=other_user, recipient=request.user)
    ).select_related("product").order_by("timestamp")

    after_id = request.GET.get("after_id")
    if after_id and after_id.isdigit():
        messages_qs = messages_qs.filter(id__gt=int(after_id))

    data = [_serialize_message(m, request.user) for m in messages_qs]
    other_profile = _get_profile(other_user)
    last_read_message_id = Message.objects.filter(
        sender=request.user,
        recipient=other_user,
        is_read=True,
    ).order_by("-id").values_list("id", flat=True).first()
    return JsonResponse({
        "messages": data,
        "unread_count": Notification.objects.filter(recipient=request.user, is_read=False).count(),
        "unread_messages_count": Message.objects.filter(recipient=request.user, is_read=False).count(),
        "is_online": bool(
            other_profile.last_seen
            and other_profile.last_seen >= timezone.now() - datetime.timedelta(minutes=5)
        ),
        "last_read_message_id": last_read_message_id,
    })


@login_required
@require_http_methods(["POST"])
def send_message(request, user_id):
    other_user = get_object_or_404(User, id=user_id)
    is_multipart = request.content_type and "multipart" in request.content_type
    if is_multipart:
        content = (request.POST.get("content") or "").strip()
        image = request.FILES.get("image")
        voice_note = request.FILES.get("voice_note")
        product_id = request.POST.get("product_id")
        reply_to_id = request.POST.get("reply_to")
    else:
        try:
            body = json.loads(request.body)
        except (json.JSONDecodeError, ValueError):
            return JsonResponse({"error": "Invalid JSON"}, status=400)
        content = (body.get("content") or "").strip()
        image = None
        voice_note = None
        product_id = body.get("product_id")
        reply_to_id = body.get("reply_to")

    if not _can_chat(request.user, other_user, product_id=product_id):
        return JsonResponse({"error": "You can only chat with friends."}, status=403)

    if not content and not image and not voice_note:
        return JsonResponse({"error": "Message cannot be empty"}, status=400)

    product_obj = None
    if product_id and str(product_id).isdigit():
        product_obj = Product.objects.filter(id=int(product_id)).filter(
            Q(seller=other_user) | Q(seller=request.user)
        ).first()

    reply_to = None
    if reply_to_id:
        reply_to = Message.objects.filter(
            id=int(reply_to_id),
        ).filter(Q(sender=request.user, recipient=other_user) | Q(sender=other_user, recipient=request.user)).first()

    msg = Message.objects.create(
        sender=request.user,
        recipient=other_user,
        product=product_obj,
        content=content,
        image=image,
        voice_note=voice_note,
        reply_to=reply_to,
    )
    actor_name = request.user.get_full_name() or request.user.username
    if product_obj:
        notif_text = f'{actor_name} messaged you about "{product_obj.title}": "{content[:45]}"'
    elif content:
        notif_text = f'{actor_name} sent you a message: "{content[:60]}"'
    elif image:
        notif_text = f"{actor_name} sent you a photo."
    else:
        notif_text = f"{actor_name} sent you a voice note."

    _create_notification(other_user, request.user, "message", notif_text[:255])
    return JsonResponse(_serialize_message(msg, request.user))


@login_required
@require_http_methods(["POST"])
def edit_message(request, message_id):
    message = get_object_or_404(Message, id=message_id, sender=request.user)
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, ValueError):
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    content = (data.get("content") or "").strip()
    if not content:
        return JsonResponse({"error": "Message cannot be empty"}, status=400)
    message.content = content
    message.edited_at = timezone.now()
    message.save(update_fields=["content", "edited_at"])
    return JsonResponse(_serialize_message(message, request.user))


@login_required
@require_http_methods(["POST"])
def delete_message(request, message_id):
    message = get_object_or_404(Message, id=message_id, sender=request.user)
    message.delete()
    return JsonResponse({"ok": True})


@login_required
@require_http_methods(["POST"])
def react_message(request, message_id):
    message = Message.objects.filter(
        id=message_id,
    ).filter(Q(sender=request.user) | Q(recipient=request.user)).first()
    if not message:
        return JsonResponse({"error": "Message not found"}, status=404)
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, ValueError):
        data = {}
    reaction = (data.get("reaction") or "").strip()[:20]
    message.reaction = "" if message.reaction == reaction else reaction
    message.save(update_fields=["reaction"])
    return JsonResponse(_serialize_message(message, request.user))


@login_required
@require_http_methods(["POST"])
def upload_story(request):
    """Accept a multipart POST with 'image' (required) and 'caption' (optional)."""
    from authentication.models import MemberProfile, Story
    if "image" not in request.FILES:
        return JsonResponse({"error": "No image file provided."}, status=400)

    caption = (request.POST.get("caption") or "").strip()[:200]
    story = Story.objects.create(
        author=request.user,
        image=request.FILES["image"],
        caption=caption,
    )
    profile, _ = MemberProfile.objects.get_or_create(
        user=request.user, defaults={"department": "computer-science"}
    )
    return JsonResponse({
        "ok": True,
        "story_id": story.id,
        "image_url": story.image.url,
        "caption": story.caption,
        "author_name": request.user.get_full_name() or request.user.username,
        "author_avatar": profile.get_avatar_url(),
        "created_at": _format_local_time(story.created_at, "%H:%M"),
    })


@login_required
@require_http_methods(["GET"])
def get_stories(request):
    """Return JSON list of stories for the story viewer."""
    from authentication.models import Story
    from django.utils import timezone
    import datetime
    cutoff = timezone.now() - datetime.timedelta(hours=24)
    # Stories are campus-wide, not restricted to accepted friends.
    stories = (
        Story.objects
        .filter(created_at__gte=cutoff)
        .select_related("author", "author__profile")
        .order_by("author_id", "-created_at")
    )
    # Group by author (stories already ordered -created_at per author)
    groups = {}
    for s in stories:
        a = s.author
        if a.id not in groups:
            author_profile = _get_profile(a)
            groups[a.id] = {
                "author_id": a.id,
                "author_name": a.get_full_name() or a.username,
                "author_avatar": author_profile.get_avatar_url(),
                "latest_image": (s.image.url if s.image else s.image_url),
                "latest_media": "video" if s.video_url else "image",
                "latest_video": s.video_url,
                "is_me": a == request.user,
                "stories": [],
            }
        groups[a.id]["stories"].append({
            "id": s.id,
            "image_url": s.image.url if s.image else s.image_url,
            "video_url": s.video_url,
            "media_type": "video" if s.video_url else "image",
            "caption": s.caption,
            "created_at": _format_local_time(s.created_at, "%H:%M"),
        })
    return JsonResponse({"groups": list(groups.values())})


@login_required
@require_http_methods(["POST"])
def delete_story(request, story_id):
    from authentication.models import Story

    story = get_object_or_404(Story, id=story_id)
    if story.author_id != request.user.id:
        return JsonResponse({"error": "You can only delete your own stories."}, status=403)

    cutoff = timezone.now() - datetime.timedelta(hours=24)
    if story.image:
        story.image.delete(save=False)
    story.delete()
    return JsonResponse({"ok": True, "expired": story.created_at < cutoff})


@login_required
@require_http_methods(["POST"])
def react_to_story(request, story_id):
    from authentication.models import Story, StoryReaction
    story = get_object_or_404(Story, id=story_id)
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, ValueError):
        data = {}
    reaction = (data.get("reaction") or "love").strip()[:20]
    existing = StoryReaction.objects.filter(story=story, user=request.user).first()
    if existing:
        if existing.reaction == reaction:
            existing.delete()
            liked = False
        else:
            existing.reaction = reaction
            existing.save(update_fields=["reaction"])
            liked = True
    else:
        StoryReaction.objects.create(story=story, user=request.user, reaction=reaction)
        liked = True
    return JsonResponse({"ok": True, "reacted": liked, "count": story.reactions.count()})


@login_required
@require_http_methods(["POST"])
def comment_story(request, story_id):
    from authentication.models import Story, StoryComment
    story = get_object_or_404(Story, id=story_id)
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, ValueError):
        data = {}
    content = (data.get("content") or "").strip()[:1000]
    if not content:
        return JsonResponse({"error": "Comment cannot be empty"}, status=400)
    comment = StoryComment.objects.create(story=story, author=request.user, content=content)
    if story.author_id != request.user.id:
        from django.http import HttpResponseRedirect
        from django.urls import reverse
        actor_name = request.user.get_full_name() or request.user.username
        Message.objects.create(
            sender=request.user,
            recipient=story.author,
            content=f'Replied to your story: "{content}"',
            story=story,
        )
        _create_notification(
            story.author,
            request.user,
            "message",
            f"{actor_name} replied to your story: \"{content[:60]}\"",
        )
    return JsonResponse({"ok": True, "id": comment.id, "author": request.user.get_full_name() or request.user.username, "content": comment.content})


@login_required
@require_http_methods(["POST"])
def share_post_to_story(request, post_id):
    from authentication.models import Story
    from django.core.files.base import ContentFile
    post = get_object_or_404(Post, id=post_id)
    story = Story(author=request.user, caption=(post.content or "Shared a post")[:200])
    if post.post_type == "video" and post.image_url:
        story.video_url = post.image_url
    elif post.post_type == "video" and post.image:
        story.video_url = post.image.url if post.image else ""
    elif post.image:
        post.image.open("rb")
        try:
            image_data = post.image.read()
        finally:
            post.image.close()
        filename = Path(post.image.name).name or f"shared-post-{post.id}.jpg"
        story.image.save(filename, ContentFile(image_data), save=False)
    elif post.image_url:
        story.image_url = post.image_url
    story.save()
    return JsonResponse({"ok": True, "story_id": story.id})
