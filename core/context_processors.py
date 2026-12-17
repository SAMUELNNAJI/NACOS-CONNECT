import re
from collections import Counter

from .models import Friend, Message, Notification, Post, SavedPost


def compute_trending_topics(limit=5):
    """Extract top #hashtags from real posts ordered by post frequency."""
    counts = Counter()
    display_case = {}
    for content in Post.objects.exclude(audience="only_me").values_list("content", flat=True)[:200]:
        if not content:
            continue
        tags_in_post = {m.lower(): m for m in re.findall(r"#([A-Za-z0-9_]{2,40})", content)}
        for low, orig in tags_in_post.items():
            counts[low] += 1
            display_case.setdefault(low, orig)

    topics = []
    for low, cnt in counts.most_common(limit):
        slug = display_case[low]
        topics.append({
            "slug": slug,
            "tag": f"#{slug}",
            "count": cnt,
            "label": f"{cnt} post{'s' if cnt != 1 else ''}",
        })
    return topics


def notifications_context(request):
    """Expose unread counts and real trending topics to every template."""
    user = getattr(request, "user", None)
    if not user or not user.is_authenticated:
        return {
            "unread_notifications_count": 0,
            "unread_messages_count": 0,
            "pending_friend_requests_count": 0,
            "saved_posts_count": 0,
            "online_friends_count": 0,
            "online_friends": [],
            "trending_topics": [],
        }
    from datetime import timedelta
    from django.utils import timezone
    from authentication.models import MemberProfile

    now = timezone.now()
    MemberProfile.objects.filter(user=user).update(last_seen=now)
    cutoff = now - timedelta(minutes=5)
    friends_list = list(Friend.get_friends(user))
    online_items = []
    online_cnt = 0
    for f in friends_list:
        fp, _ = MemberProfile.objects.get_or_create(user=f, defaults={"department": "computer-science"})
        is_on = bool(fp.last_seen and fp.last_seen >= cutoff)
        if is_on:
            online_cnt += 1
        online_items.append({
            "id": f.id,
            "username": f.username,
            "full_name": f.get_full_name() or f.username,
            "department": fp.get_department_display(),
            "avatar_url": fp.get_avatar_url(),
            "is_online": is_on,
        })
    online_items.sort(key=lambda x: (not x["is_online"], x["full_name"].lower()))
    return {
        "unread_notifications_count": Notification.objects.filter(
            recipient=user, is_read=False
        ).count(),
        "unread_messages_count": Message.objects.filter(
            recipient=user, is_read=False
        ).count(),
        "pending_friend_requests_count": Friend.objects.filter(
            to_user=user, status="pending"
        ).count(),
        "saved_posts_count": SavedPost.objects.filter(user=user).count(),
        "online_friends_count": online_cnt,
        "online_friends": online_items,
        "trending_topics": compute_trending_topics(5),
    }
