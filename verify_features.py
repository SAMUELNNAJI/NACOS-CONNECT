"""End-to-end verification of photo upload + stories using Django's test client."""
import datetime
import io
import os
import sys

import django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from PIL import Image
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db.models import Q
from django.test import Client
from django.utils import timezone

from authentication.models import MemberProfile, Story
from core.models import Friend


def make_image(name="test.png", color=(10, 120, 50)):
    buf = io.BytesIO()
    Image.new("RGB", (60, 60), color).save(buf, format="PNG")
    return SimpleUploadedFile(name, buf.getvalue(), content_type="image/png")


def ensure_user(username):
    if User.objects.filter(username=username).exists():
        return User.objects.get(username=username)
    u = User.objects.create_user(username=username, password="Passw0rd!1234")
    MemberProfile.objects.create(user=u, department="computer-science")
    return u


alice = ensure_user("alice")
bob = ensure_user("bobby")

# clean previous artifacts of these users for a repeatable run
Story.objects.filter(author__in=[alice, bob]).delete()
Friend.objects.filter(Q(from_user=alice, to_user=bob) | Q(from_user=bob, to_user=alice)).delete()
for u in (alice, bob):
    p = u.profile
    if p.avatar:
        p.avatar.delete(save=False)
    if p.cover:
        p.cover.delete(save=False)
    p.avatar = None
    p.cover = None
    p.save()

def refresh(user):
    fresh = User.objects.get(username=user.username)
    fresh.profile.refresh_from_db()
    return fresh


def check(label, cond, extra=""):
    results.append((label, bool(cond), extra))
    print(("PASS" if cond else "FAIL"), "-", label, extra)


results = []
c = Client()
ok = c.login(username="alice", password="Passw0rd!1234")
check("login as alice", ok)

# ── home page renders with new story markup ──
r = c.get("/")
check("GET / returns 200", r.status_code == 200)
check("home contains story row", b'id="storyRow"' in r.content)
check("home contains create-story modal", b'id="createStoryModal"' in r.content)
check("home contains story viewer", b'id="storyViewer"' in r.content)

# ── avatar upload ──
r = c.post("/profile/update/", {"avatar": make_image("avatar.png")})
data = r.json()
alice = refresh(alice)
check("avatar upload returns ok", r.status_code == 200 and data.get("ok"), str(data))
check("avatar saved as file", bool(alice.profile.avatar), str(alice.profile.avatar))
check("avatar URL points to /media/avatars/", str(data.get("avatar_url", "")).startswith("/media/avatars/"))

# ── avatar file served ──
r = c.get(data["avatar_url"])
check("avatar file served", r.status_code == 200)

# ── cover upload ──
r = c.post("/profile/update/", {"cover": make_image("cover.png", (200, 60, 20))})
data = r.json()
alice = refresh(alice)
check("cover upload returns ok", r.status_code == 200 and data.get("ok"), str(data))
check("cover URL points to /media/covers/", str(data.get("cover_url", "")).startswith("/media/covers/"))

# ── profile page uses uploaded images ──
r = c.get("/profile/")
check("profile page shows uploaded avatar", alice.profile.avatar.name.encode() in r.content or
      alice.profile.get_avatar_url().encode() in r.content)
check("profile page shows uploaded cover", alice.profile.get_cover_url().encode() in r.content)
check("profile page has avatar file input", b'id="avatarFileInput"' in r.content)
check("profile page has cover file input", b'id="coverFileInput"' in r.content)
check("profile page has story modal", b'id="storyModal"' in r.content)

# ── JSON profile update still works ──
import json as _json
r = c.post("/profile/update/", data=_json.dumps({"bio": "I build things."}), content_type="application/json")
check("JSON bio update ok", r.json().get("ok") and r.json().get("bio") == "I build things.")

# ── story upload ──
r = c.post("/stories/upload/", {"image": make_image("story.png"), "caption": "campus life"})
data = r.json()
check("story upload returns ok", r.status_code == 200 and data.get("ok"), str(data))
check("story saved in media/stories/", "/media/stories/" in str(data.get("image_url", "")))
check("story caption stored", Story.objects.filter(author=alice, caption="campus life").exists())

# ── stories JSON (own story visible) ──
r = c.get("/stories/")
data = r.json()
groups = data.get("groups", [])
mine = [g for g in groups if g["author_name"] and g["is_me"]]
check("stories JSON 200", r.status_code == 200)
check("own story listed in JSON", len(mine) == 1 and len(mine[0]["stories"]) == 1, str(len(groups)) + " groups")

# ── friend sees alice's story ──
Friend.objects.create(from_user=alice, to_user=bob, status="accepted")
cb = Client()
cb.login(username="bobby", password="Passw0rd!1234")
r = cb.get("/stories/")
data = r.json()
names = [g["author_name"] for g in data.get("groups", [])]
check("friend sees alice's story group", any(n.lower().startswith("alice") for n in names), str(names))

# ── non-friend does not see the story ──
ensure_user("eve")
ce = Client()
ce.login(username="eve", password="Passw0rd!1234")
r = ce.get("/stories/")
names = [g["author_name"] for g in r.json().get("groups", [])]
check("non-friend sees no stories", len(names) == 0, str(names))

# ── story viewer assets exist ──
r = c.get("/stories/")
urls = [s["image_url"] for g in r.json()["groups"] for s in g["stories"]]
for u in urls:
    rr = c.get(u)
    check("story image served: " + u, rr.status_code == 200)

# ── cleanup test artifacts ──
def safe_delete(fieldfile):
    if not fieldfile:
        return
    try:
        fieldfile.delete(save=False)
    except PermissionError:
        # Windows may briefly hold a handle open; retry once after a moment
        import time
        time.sleep(0.3)
        try:
            fieldfile.delete(save=False)
        except Exception:
            pass


for username in ("alice", "bobby", "eve"):
    u = User.objects.filter(username=username).first()
    if not u:
        continue
    profile = u.profile
    safe_delete(profile.avatar)
    safe_delete(profile.cover)
    for s in Story.objects.filter(author=u):
        safe_delete(s.image)
        s.delete()
    u.delete()

print("cleanup done")

failed = [r for r in results if not r[1]]
print("\n%d checks, %d failed" % (len(results), len(failed)))
sys.exit(1 if failed else 0)
