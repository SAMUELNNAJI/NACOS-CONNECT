import datetime
import json
from functools import wraps

from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from authentication.models import MemberProfile, Story
from core.models import (
    CommunityGroup,
    LibraryResource,
    Message,
    Notification,
    Post,
    PostComment,
    PostLike,
    Product,
)

from .models import AdminActionLog, SupportTicket, SuspensionAppeal


def admin_api_required(view_func):
    """Ensure API requests come from authenticated staff members."""
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_staff:
            return JsonResponse({"error": "Staff authorization required."}, status=403)
        return view_func(request, *args, **kwargs)
    return _wrapped


def _get_or_create_profile(user):
    profile, _ = MemberProfile.objects.get_or_create(
        user=user,
        defaults={"department": "computer-science"},
    )
    return profile


def _log_action(admin_user, action_type, target_type, target_id, target_label, reason=""):
    AdminActionLog.objects.create(
        admin=admin_user,
        action_type=action_type,
        target_type=target_type,
        target_id=target_id,
        target_label=str(target_label)[:200],
        reason=reason,
    )


def _notify_user(recipient, actor, message, post=None):
    if not recipient or recipient_id_eq(recipient, actor):
        return
    Notification.objects.create(
        recipient=recipient,
        actor=actor,
        notif_type="moderation",
        post=post,
        message=message[:255],
    )


def recipient_id_eq(a, b):
    return getattr(a, "id", None) == getattr(b, "id", None)


def _parse_json(request):
    try:
        return json.loads(request.body or "{}")
    except Exception:
        return {}


def _build_dashboard_stats(days=14):
    days = max(7, min(int(days), 30))
    now = timezone.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    seven_days_ago = now - datetime.timedelta(days=7)
    cutoff_24h = now - datetime.timedelta(hours=24)
    online_cutoff = now - datetime.timedelta(minutes=15)

    total_users = User.objects.count()
    new_today = User.objects.filter(date_joined__gte=today_start).count()
    new_7d = User.objects.filter(date_joined__gte=seven_days_ago).count()
    online_now = MemberProfile.objects.filter(last_seen__gte=online_cutoff).count()
    active_24h = MemberProfile.objects.filter(last_seen__gte=cutoff_24h).count()
    suspended_count = MemberProfile.objects.filter(is_suspended=True).count()
    pending_appeals = SuspensionAppeal.objects.filter(status="pending").count()
    open_tickets = SupportTicket.objects.filter(status__in=["open", "in_progress"]).count()

    total_posts = Post.objects.count()
    active_posts = Post.objects.filter(is_removed=False).count()
    removed_posts = Post.objects.filter(is_removed=True).count()

    total_products = Product.objects.count()
    active_products = Product.objects.filter(is_removed=False).count()
    removed_products = Product.objects.filter(is_removed=True).count()

    total_resources = LibraryResource.objects.count()
    active_resources = LibraryResource.objects.filter(is_removed=False).count()
    removed_resources = LibraryResource.objects.filter(is_removed=True).count()

    active_stories = Story.objects.filter(created_at__gte=cutoff_24h).count()
    total_groups = CommunityGroup.objects.count()
    total_messages = Message.objects.count()
    total_comments = PostComment.objects.count()
    total_likes = PostLike.objects.count()

    # Daily growth series
    start_date = (now - datetime.timedelta(days=days - 1)).date()
    date_keys = [start_date + datetime.timedelta(days=i) for i in range(days)]
    labels = [d.strftime("%b %d") for d in date_keys]
    idx_map = {d: i for i, d in enumerate(date_keys)}

    signups_series = [0] * days
    posts_series = [0] * days
    products_series = [0] * days
    resources_series = [0] * days

    start_dt = timezone.make_aware(datetime.datetime.combine(start_date, datetime.time.min))

    for dt in User.objects.filter(date_joined__gte=start_dt).values_list("date_joined", flat=True):
        d = timezone.localtime(dt).date()
        if d in idx_map:
            signups_series[idx_map[d]] += 1

    for dt in Post.objects.filter(created_at__gte=start_dt).values_list("created_at", flat=True):
        d = timezone.localtime(dt).date()
        if d in idx_map:
            posts_series[idx_map[d]] += 1

    for dt in Product.objects.filter(created_at__gte=start_dt).values_list("created_at", flat=True):
        d = timezone.localtime(dt).date()
        if d in idx_map:
            products_series[idx_map[d]] += 1

    for dt in LibraryResource.objects.filter(created_at__gte=start_dt).values_list("created_at", flat=True):
        d = timezone.localtime(dt).date()
        if d in idx_map:
            resources_series[idx_map[d]] += 1

    # Department distribution
    dept_map = dict(MemberProfile.DEPARTMENTS)
    dept_counts = (
        MemberProfile.objects.values("department")
        .annotate(total=Count("id"))
        .order_by("-total")
    )
    dept_labels = [dept_map.get(row["department"], row["department"]) for row in dept_counts]
    dept_values = [row["total"] for row in dept_counts]

    # Recent site activities (combined feed)
    activities = []
    for u in User.objects.order_by("-date_joined")[:8]:
        activities.append({
            "kind": "signup",
            "title": f"{u.get_full_name() or u.username} joined NACOS Connect",
            "meta": f"@{u.username}",
            "time": timezone.localtime(u.date_joined).strftime("%b %d, %H:%M"),
            "ts": u.date_joined.timestamp(),
        })
    for p in Post.objects.select_related("author").order_by("-created_at")[:8]:
        snippet = (p.content or p.event_title or "Shared media")[:55]
        activities.append({
            "kind": "post" if not p.is_removed else "takedown",
            "title": f"{p.author.get_full_name() or p.author.username} posted: \"{snippet}\"",
            "meta": "Taken down" if p.is_removed else p.post_type.title(),
            "time": timezone.localtime(p.created_at).strftime("%b %d, %H:%M"),
            "ts": p.created_at.timestamp(),
        })
    for pr in Product.objects.select_related("seller").order_by("-created_at")[:6]:
        activities.append({
            "kind": "product" if not pr.is_removed else "takedown",
            "title": f"{pr.seller.get_full_name() or pr.seller.username} listed \"{pr.title}\"",
            "meta": f"₦{pr.price:,.0f}" + (" · Removed" if pr.is_removed else ""),
            "time": timezone.localtime(pr.created_at).strftime("%b %d, %H:%M"),
            "ts": pr.created_at.timestamp(),
        })
    for res in LibraryResource.objects.select_related("uploader").order_by("-created_at")[:6]:
        activities.append({
            "kind": "library" if not res.is_removed else "takedown",
            "title": f"{res.uploader.get_full_name() or res.uploader.username} uploaded \"{res.title}\"",
            "meta": res.resource_type.upper() + (" · Removed" if res.is_removed else ""),
            "time": timezone.localtime(res.created_at).strftime("%b %d, %H:%M"),
            "ts": res.created_at.timestamp(),
        })
    for ap in SuspensionAppeal.objects.select_related("user").order_by("-created_at")[:6]:
        activities.append({
            "kind": "appeal",
            "title": f"@{ap.user.username} submitted a suspension appeal",
            "meta": ap.get_status_display(),
            "time": timezone.localtime(ap.created_at).strftime("%b %d, %H:%M"),
            "ts": ap.created_at.timestamp(),
        })
    for log in AdminActionLog.objects.select_related("admin").order_by("-created_at")[:8]:
        actor = log.admin.username if log.admin else "system"
        activities.append({
            "kind": "admin",
            "title": f"@{actor} · {log.action_type.replace('_', ' ')} ({log.target_label})",
            "meta": log.reason[:60] if log.reason else log.target_type,
            "time": timezone.localtime(log.created_at).strftime("%b %d, %H:%M"),
            "ts": log.created_at.timestamp(),
        })

    activities.sort(key=lambda x: x["ts"], reverse=True)

    return {
        "kpis": {
            "total_users": total_users,
            "new_today": new_today,
            "new_7d": new_7d,
            "online_now": online_now,
            "active_24h": active_24h,
            "suspended_count": suspended_count,
            "pending_appeals": pending_appeals,
            "open_tickets": open_tickets,
            "total_posts": total_posts,
            "active_posts": active_posts,
            "removed_posts": removed_posts,
            "total_products": total_products,
            "active_products": active_products,
            "removed_products": removed_products,
            "total_resources": total_resources,
            "active_resources": active_resources,
            "removed_resources": removed_resources,
            "active_stories": active_stories,
            "total_groups": total_groups,
            "total_messages": total_messages,
            "total_comments": total_comments,
            "total_likes": total_likes,
        },
        "charts": {
            "labels": labels,
            "signups": signups_series,
            "posts": posts_series,
            "products": products_series,
            "resources": resources_series,
            "dept_labels": dept_labels,
            "dept_values": dept_values,
            "engagement": {
                "labels": ["Posts", "Likes", "Comments", "Marketplace", "eLibrary", "Groups", "Stories"],
                "values": [active_posts, total_likes, total_comments, active_products, active_resources, total_groups, active_stories],
            },
        },
        "activities": activities[:20],
    }


@staff_member_required(login_url="authentication:login")
def dashboard(request):
    stats = _build_dashboard_stats(days=14)
    return render(
        request,
        "administration/dashboard.html",
        {
            "initial_stats_json": json.dumps(stats),
            "admin_user": request.user,
        },
    )


@admin_api_required
@require_http_methods(["GET"])
def api_stats(request):
    days = request.GET.get("days", 14)
    return JsonResponse({"ok": True, **_build_dashboard_stats(days=days)})


@admin_api_required
@require_http_methods(["GET"])
def api_users(request):
    q = (request.GET.get("q") or "").strip()
    flt = request.GET.get("filter", "all")
    qs = User.objects.select_related("profile").annotate(
        posts_count=Count("posts", distinct=True),
        products_count=Count("products", distinct=True),
    ).order_by("-date_joined")

    if q:
        qs = qs.filter(
            Q(username__icontains=q)
            | Q(first_name__icontains=q)
            | Q(last_name__icontains=q)
            | Q(email__icontains=q)
        )
    if flt == "suspended":
        qs = qs.filter(profile__is_suspended=True)
    elif flt == "active":
        qs = qs.filter(Q(profile__is_suspended=False) | Q(profile__isnull=True))
    elif flt == "staff":
        qs = qs.filter(is_staff=True)

    now = timezone.now()
    online_cutoff = now - datetime.timedelta(minutes=15)
    users_data = []
    for u in qs[:150]:
        prof = getattr(u, "profile", None)
        is_online = bool(prof and prof.last_seen and prof.last_seen >= online_cutoff)
        users_data.append({
            "id": u.id,
            "username": u.username,
            "full_name": u.get_full_name() or u.username,
            "email": u.email,
            "department": prof.get_department_display() if prof else "Member",
            "avatar_url": prof.get_avatar_url() if prof else "",
            "is_staff": u.is_staff,
            "is_superuser": u.is_superuser,
            "is_suspended": bool(prof and prof.is_suspended),
            "suspension_reason": prof.suspension_reason if prof else "",
            "suspended_at": timezone.localtime(prof.suspended_at).strftime("%b %d, %Y %H:%M") if (prof and prof.suspended_at) else "",
            "is_online": is_online,
            "date_joined": timezone.localtime(u.date_joined).strftime("%b %d, %Y"),
            "posts_count": u.posts_count,
            "products_count": u.products_count,
            "is_self": u.id == request.user.id,
        })
    return JsonResponse({"ok": True, "users": users_data})


@admin_api_required
@require_http_methods(["POST"])
def api_user_action(request, user_id):
    target = get_object_or_404(User, id=user_id)
    data = _parse_json(request)
    action = data.get("action")
    reason = (data.get("reason") or "").strip()

    if target.id == request.user.id and action in {"suspend", "toggle_staff"}:
        return JsonResponse({"error": "You cannot perform this action on your own account."}, status=400)
    if target.is_superuser and not request.user.is_superuser:
        return JsonResponse({"error": "Only a superuser can modify another superuser."}, status=403)

    prof = _get_or_create_profile(target)
    now = timezone.now()

    if action == "suspend":
        final_reason = reason or "Violation of NACOS Connect community standards."
        prof.is_suspended = True
        prof.suspension_reason = final_reason
        prof.suspended_at = now
        prof.suspended_by = request.user
        prof.save()
        _log_action(request.user, "suspend_account", "user", target.id, f"@{target.username}", final_reason)
        return JsonResponse({"ok": True, "message": f"@{target.username} has been suspended."})

    if action == "activate":
        prof.is_suspended = False
        prof.suspension_reason = ""
        prof.suspended_at = None
        prof.suspended_by = None
        prof.save()
        SuspensionAppeal.objects.filter(user=target, status="pending").update(
            status="approved",
            admin_note=reason or "Account reactivated by administrator.",
            reviewed_by=request.user,
            reviewed_at=now,
        )
        _notify_user(target, request.user, "Your NACOS Connect account has been reactivated. Welcome back!")
        _log_action(request.user, "activate_account", "user", target.id, f"@{target.username}", reason)
        return JsonResponse({"ok": True, "message": f"@{target.username} has been reactivated."})

    if action == "toggle_staff":
        target.is_staff = not target.is_staff
        target.save(update_fields=["is_staff"])
        state_lbl = "promoted_staff" if target.is_staff else "revoked_staff"
        _log_action(request.user, state_lbl, "user", target.id, f"@{target.username}", reason)
        return JsonResponse({
            "ok": True,
            "is_staff": target.is_staff,
            "message": f"@{target.username} is now {'an Admin' if target.is_staff else 'a regular member'}.",
        })

    return JsonResponse({"error": "Invalid action."}, status=400)


@admin_api_required
@require_http_methods(["GET"])
def api_appeals(request):
    status_filter = request.GET.get("status", "pending")
    qs = SuspensionAppeal.objects.select_related("user", "user__profile", "reviewed_by").order_by("-created_at")
    if status_filter != "all":
        qs = qs.filter(status=status_filter)

    appeals = []
    for ap in qs[:100]:
        prof = getattr(ap.user, "profile", None)
        appeals.append({
            "id": ap.id,
            "user_id": ap.user.id,
            "username": ap.user.username,
            "full_name": ap.user.get_full_name() or ap.user.username,
            "email": ap.user.email,
            "avatar_url": prof.get_avatar_url() if prof else "",
            "is_suspended": bool(prof and prof.is_suspended),
            "suspension_reason": ap.suspension_reason_snapshot or (prof.suspension_reason if prof else ""),
            "message": ap.message,
            "evidence_url": ap.evidence.url if ap.evidence else "",
            "status": ap.status,
            "status_display": ap.get_status_display(),
            "admin_note": ap.admin_note,
            "reviewed_by": ap.reviewed_by.username if ap.reviewed_by else "",
            "created_at": timezone.localtime(ap.created_at).strftime("%b %d, %Y %H:%M"),
        })
    return JsonResponse({"ok": True, "appeals": appeals})


@admin_api_required
@require_http_methods(["POST"])
def api_appeal_action(request, appeal_id):
    appeal = get_object_or_404(SuspensionAppeal, id=appeal_id)
    data = _parse_json(request)
    action = data.get("action")
    note = (data.get("note") or "").strip()
    now = timezone.now()

    if action == "approve":
        prof = _get_or_create_profile(appeal.user)
        prof.is_suspended = False
        prof.suspension_reason = ""
        prof.suspended_at = None
        prof.suspended_by = None
        prof.save()

        appeal.status = "approved"
        appeal.admin_note = note or "Appeal approved. Account reactivated."
        appeal.reviewed_by = request.user
        appeal.reviewed_at = now
        appeal.save()

        SuspensionAppeal.objects.filter(user=appeal.user, status="pending").exclude(id=appeal.id).update(
            status="approved",
            admin_note=appeal.admin_note,
            reviewed_by=request.user,
            reviewed_at=now,
        )
        _notify_user(appeal.user, request.user, "Your suspension appeal was approved and your account is active again!")
        _log_action(request.user, "approve_appeal", "appeal", appeal.id, f"@{appeal.user.username}", appeal.admin_note)
        return JsonResponse({"ok": True, "message": f"Appeal approved and @{appeal.user.username} reactivated."})

    if action == "reject":
        appeal.status = "rejected"
        appeal.admin_note = note or "Your account remains suspended following review."
        appeal.reviewed_by = request.user
        appeal.reviewed_at = now
        appeal.save()
        _log_action(request.user, "reject_appeal", "appeal", appeal.id, f"@{appeal.user.username}", appeal.admin_note)
        return JsonResponse({"ok": True, "message": f"Appeal from @{appeal.user.username} declined."})

    return JsonResponse({"error": "Invalid action."}, status=400)


@admin_api_required
@require_http_methods(["GET"])
def api_posts(request):
    q = (request.GET.get("q") or "").strip()
    status = request.GET.get("status", "all")
    qs = Post.objects.select_related("author", "author__profile", "group").annotate(
        likes_count=Count("likes", distinct=True),
        comments_count=Count("comments", distinct=True),
    ).order_by("-created_at")

    if q:
        qs = qs.filter(Q(content__icontains=q) | Q(author__username__icontains=q) | Q(event_title__icontains=q))
    if status == "active":
        qs = qs.filter(is_removed=False)
    elif status == "removed":
        qs = qs.filter(is_removed=True)

    posts = []
    for p in qs[:100]:
        img = p.image.url if p.image else p.image_url
        posts.append({
            "id": p.id,
            "author_id": p.author_id,
            "author_username": p.author.username,
            "author_name": p.author.get_full_name() or p.author.username,
            "content": p.content or p.event_title or "(Media post)",
            "post_type": p.post_type,
            "image_url": img,
            "group_name": p.group.name if p.group else "",
            "audience": p.audience,
            "likes_count": p.likes_count,
            "comments_count": p.comments_count,
            "is_removed": p.is_removed,
            "removed_reason": p.removed_reason,
            "created_at": timezone.localtime(p.created_at).strftime("%b %d, %Y %H:%M"),
        })
    return JsonResponse({"ok": True, "posts": posts})


@admin_api_required
@require_http_methods(["POST"])
def api_post_action(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    data = _parse_json(request)
    action = data.get("action")
    reason = (data.get("reason") or "").strip()

    if action == "takedown":
        final_reason = reason or "Post removed for violating community standards."
        post.is_removed = True
        post.removed_reason = final_reason[:255]
        post.removed_at = timezone.now()
        post.removed_by = request.user
        post.save()
        _notify_user(post.author, request.user, f"Your post was taken down by an admin: {final_reason}", post=post)
        _log_action(request.user, "takedown_post", "post", post.id, f"Post #{post.id} by @{post.author.username}", final_reason)
        return JsonResponse({"ok": True, "message": f"Post #{post.id} taken down."})

    if action == "restore":
        post.is_removed = False
        post.removed_reason = ""
        post.removed_at = None
        post.removed_by = None
        post.save()
        _notify_user(post.author, request.user, "Your post has been restored by an administrator.", post=post)
        _log_action(request.user, "restore_post", "post", post.id, f"Post #{post.id} by @{post.author.username}", reason)
        return JsonResponse({"ok": True, "message": f"Post #{post.id} restored."})

    if action == "delete":
        label = f"Post #{post.id} by @{post.author.username}"
        post.delete()
        _log_action(request.user, "delete_post", "post", post_id, label, reason)
        return JsonResponse({"ok": True, "message": f"Post #{post_id} permanently deleted."})

    return JsonResponse({"error": "Invalid action."}, status=400)


@admin_api_required
@require_http_methods(["GET"])
def api_products(request):
    q = (request.GET.get("q") or "").strip()
    status = request.GET.get("status", "all")
    qs = Product.objects.select_related("seller").order_by("-created_at")

    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q) | Q(seller__username__icontains=q))
    if status == "active":
        qs = qs.filter(is_removed=False)
    elif status == "removed":
        qs = qs.filter(is_removed=True)

    items = []
    for pr in qs[:100]:
        items.append({
            "id": pr.id,
            "title": pr.title,
            "description": pr.description[:140],
            "price": f"{pr.price:,.2f}",
            "category": pr.get_category_display(),
            "seller_username": pr.seller.username,
            "seller_name": pr.seller.get_full_name() or pr.seller.username,
            "image_url": pr.image_url,
            "is_removed": pr.is_removed,
            "removed_reason": pr.removed_reason,
            "created_at": timezone.localtime(pr.created_at).strftime("%b %d, %Y %H:%M"),
        })
    return JsonResponse({"ok": True, "products": items})


@admin_api_required
@require_http_methods(["POST"])
def api_product_action(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    data = _parse_json(request)
    action = data.get("action")
    reason = (data.get("reason") or "").strip()

    if action == "takedown":
        final_reason = reason or "Listing did not meet NACOS Marketplace standards."
        product.is_removed = True
        product.removed_reason = final_reason[:255]
        product.removed_at = timezone.now()
        product.removed_by = request.user
        product.save()
        _notify_user(product.seller, request.user, f"Your listing \"{product.title}\" was taken down: {final_reason}")
        _log_action(request.user, "takedown_product", "product", product.id, product.title, final_reason)
        return JsonResponse({"ok": True, "message": f"Listing \"{product.title}\" taken down."})

    if action == "restore":
        product.is_removed = False
        product.removed_reason = ""
        product.removed_at = None
        product.removed_by = None
        product.save()
        _notify_user(product.seller, request.user, f"Your marketplace listing \"{product.title}\" has been restored.")
        _log_action(request.user, "restore_product", "product", product.id, product.title, reason)
        return JsonResponse({"ok": True, "message": f"Listing \"{product.title}\" restored."})

    if action == "delete":
        title = product.title
        product.delete()
        _log_action(request.user, "delete_product", "product", product_id, title, reason)
        return JsonResponse({"ok": True, "message": f"Listing \"{title}\" permanently deleted."})

    return JsonResponse({"error": "Invalid action."}, status=400)


@admin_api_required
@require_http_methods(["GET"])
def api_resources(request):
    q = (request.GET.get("q") or "").strip()
    status = request.GET.get("status", "all")
    qs = LibraryResource.objects.select_related("uploader").order_by("-created_at")

    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(category__icontains=q) | Q(uploader__username__icontains=q))
    if status == "active":
        qs = qs.filter(is_removed=False)
    elif status == "removed":
        qs = qs.filter(is_removed=True)

    items = []
    for res in qs[:100]:
        items.append({
            "id": res.id,
            "title": res.title,
            "description": res.description[:140],
            "category": res.category or "General",
            "resource_type": res.get_resource_type_display(),
            "uploader_username": res.uploader.username,
            "uploader_name": res.uploader.get_full_name() or res.uploader.username,
            "downloads": res.downloads,
            "is_removed": res.is_removed,
            "removed_reason": res.removed_reason,
            "created_at": timezone.localtime(res.created_at).strftime("%b %d, %Y %H:%M"),
        })
    return JsonResponse({"ok": True, "resources": items})


@admin_api_required
@require_http_methods(["POST"])
def api_resource_action(request, resource_id):
    resource = get_object_or_404(LibraryResource, id=resource_id)
    data = _parse_json(request)
    action = data.get("action")
    reason = (data.get("reason") or "").strip()

    if action == "takedown":
        final_reason = reason or "Resource removed for not meeting eLibrary guidelines."
        resource.is_removed = True
        resource.removed_reason = final_reason[:255]
        resource.removed_at = timezone.now()
        resource.removed_by = request.user
        resource.save()
        _notify_user(resource.uploader, request.user, f"Your eLibrary resource \"{resource.title}\" was taken down: {final_reason}")
        _log_action(request.user, "takedown_resource", "resource", resource.id, resource.title, final_reason)
        return JsonResponse({"ok": True, "message": f"Resource \"{resource.title}\" taken down."})

    if action == "restore":
        resource.is_removed = False
        resource.removed_reason = ""
        resource.removed_at = None
        resource.removed_by = None
        resource.save()
        _notify_user(resource.uploader, request.user, f"Your eLibrary resource \"{resource.title}\" has been restored.")
        _log_action(request.user, "restore_resource", "resource", resource.id, resource.title, reason)
        return JsonResponse({"ok": True, "message": f"Resource \"{resource.title}\" restored."})

    if action == "delete":
        title = resource.title
        resource.delete()
        _log_action(request.user, "delete_resource", "resource", resource_id, title, reason)
        return JsonResponse({"ok": True, "message": f"Resource \"{title}\" permanently deleted."})

    return JsonResponse({"error": "Invalid action."}, status=400)


@admin_api_required
@require_http_methods(["GET"])
def api_community(request):
    cutoff = timezone.now() - datetime.timedelta(hours=24)
    stories = [
        {
            "id": s.id,
            "author_username": s.author.username,
            "author_name": s.author.get_full_name() or s.author.username,
            "caption": s.caption,
            "image_url": s.image.url if s.image else s.image_url,
            "created_at": timezone.localtime(s.created_at).strftime("%b %d, %H:%M"),
        }
        for s in Story.objects.filter(created_at__gte=cutoff).select_related("author").order_by("-created_at")[:50]
    ]
    groups = [
        {
            "id": g.id,
            "name": g.name,
            "category": g.get_category_display(),
            "privacy": g.get_privacy_display(),
            "members_count": g.members_count,
            "creator": g.creator.username if g.creator else "System",
            "created_at": timezone.localtime(g.created_at).strftime("%b %d, %Y"),
        }
        for g in CommunityGroup.objects.select_related("creator").annotate(members_count=Count("memberships")).order_by("-created_at")[:50]
    ]
    return JsonResponse({"ok": True, "stories": stories, "groups": groups})


@admin_api_required
@require_http_methods(["POST"])
def api_delete_story(request, story_id):
    story = get_object_or_404(Story, id=story_id)
    author_name = story.author.username
    if story.image:
        story.image.delete(save=False)
    story.delete()
    _log_action(request.user, "delete_story", "story", story_id, f"Story #{story_id} by @{author_name}", "Removed by admin")
    return JsonResponse({"ok": True, "message": "Story removed."})


@admin_api_required
@require_http_methods(["POST"])
def api_delete_group(request, group_id):
    group = get_object_or_404(CommunityGroup, id=group_id)
    name = group.name
    group.delete()
    _log_action(request.user, "delete_group", "group", group_id, name, "Removed by admin")
    return JsonResponse({"ok": True, "message": f"Group \"{name}\" removed."})


@admin_api_required
@require_http_methods(["GET"])
def api_logs(request):
    logs = [
        {
            "id": l.id,
            "admin": l.admin.username if l.admin else "system",
            "action_type": l.action_type.replace("_", " ").title(),
            "target_type": l.target_type.title(),
            "target_label": l.target_label,
            "reason": l.reason,
            "created_at": timezone.localtime(l.created_at).strftime("%b %d, %Y %H:%M"),
        }
        for l in AdminActionLog.objects.select_related("admin").order_by("-created_at")[:100]
    ]
    return JsonResponse({"ok": True, "logs": logs})


@admin_api_required
@require_http_methods(["GET"])
def api_tickets(request):
    status_filter = request.GET.get("status", "open")
    q = (request.GET.get("q") or "").strip()
    qs = SupportTicket.objects.select_related("user", "user__profile", "handled_by").order_by("-created_at")
    if status_filter != "all":
        qs = qs.filter(status=status_filter)
    if q:
        qs = qs.filter(Q(subject__icontains=q) | Q(details__icontains=q) | Q(user__username__icontains=q))

    tickets = []
    for t in qs[:100]:
        prof = getattr(t.user, "profile", None)
        tickets.append({
            "id": t.id,
            "username": t.user.username,
            "full_name": t.user.get_full_name() or t.user.username,
            "email": t.user.email,
            "avatar_url": prof.get_avatar_url() if prof else "",
            "subject": t.subject,
            "details": t.details,
            "status": t.status,
            "status_display": t.get_status_display(),
            "admin_reply": t.admin_reply,
            "handled_by": t.handled_by.username if t.handled_by else "",
            "created_at": timezone.localtime(t.created_at).strftime("%b %d, %Y %H:%M"),
        })
    return JsonResponse({"ok": True, "tickets": tickets})


@admin_api_required
@require_http_methods(["POST"])
def api_ticket_action(request, ticket_id):
    ticket = get_object_or_404(SupportTicket, id=ticket_id)
    data = _parse_json(request)
    action = data.get("action")
    reply = (data.get("reply") or "").strip()
    now = timezone.now()

    if action == "in_progress":
        ticket.status = "in_progress"
        if reply:
            ticket.admin_reply = reply
        ticket.handled_by = request.user
        ticket.handled_at = now
        ticket.save()
        _log_action(request.user, "ticket_in_progress", "ticket", ticket.id, ticket.subject, reply)
        return JsonResponse({"ok": True, "message": f"Ticket #{ticket.id} marked In Progress."})

    if action == "resolve":
        ticket.status = "resolved"
        ticket.admin_reply = reply or "Your support request has been resolved by the NACOS team."
        ticket.handled_by = request.user
        ticket.handled_at = now
        ticket.save()
        _notify_user(ticket.user, request.user, f"Support reply on \"{ticket.subject}\": {ticket.admin_reply}")
        _log_action(request.user, "resolve_ticket", "ticket", ticket.id, ticket.subject, ticket.admin_reply)
        return JsonResponse({"ok": True, "message": f"Ticket #{ticket.id} resolved and user notified."})

    return JsonResponse({"error": "Invalid action."}, status=400)


@login_required
def suspended_checkpoint(request):
    """Facebook-style suspended account checkpoint & appeal submission page."""
    if request.user.is_staff:
        return redirect("administration:dashboard")

    profile = _get_or_create_profile(request.user)
    if not profile.is_suspended:
        return redirect("core:home")

    appeals = SuspensionAppeal.objects.filter(user=request.user).order_by("-created_at")
    has_pending = appeals.filter(status="pending").exists()
    submitted_ok = False
    error_msg = ""

    if request.method == "POST":
        if has_pending:
            error_msg = "You already have an appeal under review. Please wait for our moderation team."
        else:
            message = (request.POST.get("message") or "").strip()
            evidence = request.FILES.get("evidence")
            if len(message) < 10:
                error_msg = "Please provide a clear explanation (at least 10 characters)."
            elif evidence and evidence.size > 5 * 1024 * 1024:
                error_msg = "Evidence image must be 5 MB or smaller."
            else:
                SuspensionAppeal.objects.create(
                    user=request.user,
                    suspension_reason_snapshot=profile.suspension_reason,
                    message=message[:2000],
                    evidence=evidence,
                )
                submitted_ok = True
                has_pending = True

    return render(
        request,
        "administration/suspended.html",
        {
            "profile": profile,
            "appeals": appeals,
            "has_pending": has_pending,
            "submitted_ok": submitted_ok,
            "error_msg": error_msg,
        },
    )
