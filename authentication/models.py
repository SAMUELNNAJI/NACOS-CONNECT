from django.contrib.auth.models import User
from django.db import models


class MemberProfile(models.Model):
    DEPARTMENTS = [
        ("computer-science", "Computer Science"),
        ("cyber-security", "Cyber Security"),
        ("software-web-development", "Software & Web Development"),
        ("artificial-intelligence", "Artificial Intelligence"),
        ("networking", "Networking"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    middle_name = models.CharField(max_length=150, blank=True)
    department = models.CharField(max_length=40, choices=DEPARTMENTS)
    bio = models.TextField(max_length=300, blank=True, default="")
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)
    cover = models.ImageField(upload_to="covers/", blank=True, null=True)
    # Legacy URL fields kept so old data still works
    avatar_url = models.URLField(blank=True, default="")
    cover_url = models.URLField(blank=True, default="")
    last_seen = models.DateTimeField(null=True, blank=True)
    is_suspended = models.BooleanField(default=False)
    suspension_reason = models.TextField(blank=True, default="")
    suspended_at = models.DateTimeField(null=True, blank=True)
    suspended_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="suspended_profiles",
    )

    def get_avatar_url(self):
        """Return the best available avatar URL."""
        if self.avatar:
            return self.avatar.url
        return self.avatar_url or ""

    def get_cover_url(self):
        """Return the best available cover URL."""
        if self.cover:
            return self.cover.url
        return self.cover_url or ""

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username}'s profile"


class Story(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name="stories")
    image = models.ImageField(upload_to="stories/", blank=True, null=True)
    image_url = models.URLField(blank=True, default="")
    video_url = models.URLField(blank=True, default="")
    caption = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.author.username}'s story at {self.created_at:%Y-%m-%d %H:%M}"


class StoryReaction(models.Model):
    story = models.ForeignKey(Story, on_delete=models.CASCADE, related_name="reactions")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="story_reactions")
    reaction = models.CharField(max_length=20, default="love")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("story", "user")


class StoryComment(models.Model):
    story = models.ForeignKey(Story, on_delete=models.CASCADE, related_name="comments")
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name="story_comments")
    content = models.TextField(max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
