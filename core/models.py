from django.conf import settings
from django.db import models


class Product(models.Model):
    CATEGORIES = [
        ("electronics", "Electronics"),
        ("fashion", "Fashion"),
        ("books", "Books & study materials"),
        ("services", "Services"),
        ("other", "Other"),
    ]

    seller = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="products")
    title = models.CharField(max_length=120)
    description = models.TextField(max_length=1000)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(max_length=20, choices=CATEGORIES)
    contact = models.CharField(max_length=150, help_text="Phone number, email, or social handle for buyers.")
    image_url = models.TextField(blank=True, verbose_name="Product image URL")
    is_removed = models.BooleanField(default=False)
    removed_reason = models.CharField(max_length=255, blank=True, default="")
    removed_at = models.DateTimeField(null=True, blank=True)
    removed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="removed_products",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class Friend(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("accepted", "Accepted"),
        ("rejected", "Rejected"),
        ("blocked", "Blocked"),
    ]

    from_user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="sent_requests")
    to_user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="received_requests")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        unique_together = ("from_user", "to_user")

    def __str__(self):
        return f"{self.from_user} → {self.to_user} ({self.status})"

    @classmethod
    def are_friends(cls, user1, user2):
        return cls.objects.filter(
            models.Q(from_user=user1, to_user=user2) | models.Q(from_user=user2, to_user=user1),
            status="accepted",
        ).exists()

    @classmethod
    def get_friends(cls, user):
        accepted = cls.objects.filter(
            models.Q(from_user=user) | models.Q(to_user=user),
            status="accepted",
        )
        friends = []
        for rel in accepted.select_related("from_user", "to_user"):
            friend = rel.to_user if rel.from_user == user else rel.from_user
            friends.append(friend)
        return friends

    @classmethod
    def get_pending_received(cls, user):
        return cls.objects.filter(to_user=user, status="pending").select_related("from_user")

    @classmethod
    def get_pending_sent(cls, user):
        return cls.objects.filter(from_user=user, status="pending").select_related("to_user")

    @classmethod
    def get_relationship(cls, user1, user2):
        return cls.objects.filter(
            models.Q(from_user=user1, to_user=user2) | models.Q(from_user=user2, to_user=user1)
        ).first()


class Message(models.Model):
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="sent_messages")
    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="received_messages")
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True, related_name="inquiries")
    shared_post = models.ForeignKey("Post", on_delete=models.SET_NULL, null=True, blank=True, related_name="shared_messages")
    story = models.ForeignKey("authentication.Story", on_delete=models.SET_NULL, null=True, blank=True, related_name="messages")
    reply_to = models.ForeignKey("self", null=True, blank=True, on_delete=models.SET_NULL, related_name="replies")
    content = models.TextField(blank=True, default="")
    image = models.ImageField(upload_to="chat_images/", blank=True, null=True)
    voice_note = models.FileField(upload_to="chat_voices/", blank=True, null=True)
    reaction = models.CharField(max_length=20, blank=True, default="")
    timestamp = models.DateTimeField(auto_now_add=True)
    edited_at = models.DateTimeField(null=True, blank=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ["-timestamp"]

    def __str__(self):
        return f"{self.sender} → {self.recipient}: {self.content[:30]}"


class Post(models.Model):
    POST_TYPES = [
        ("text", "Text"),
        ("photo", "Photo"),
        ("video", "Video"),
        ("feeling", "Feeling"),
        ("event", "Event"),
    ]

    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="posts")
    group = models.ForeignKey("CommunityGroup", on_delete=models.CASCADE, null=True, blank=True, related_name="feed_posts")
    content = models.TextField(blank=True, default="")
    post_type = models.CharField(max_length=10, choices=POST_TYPES, default="text")
    image = models.ImageField(upload_to="posts/", blank=True, null=True)
    image_url = models.URLField(blank=True, default="")
    feeling_emoji = models.CharField(max_length=10, blank=True, default="")
    feeling_label = models.CharField(max_length=50, blank=True, default="")
    event_title = models.CharField(max_length=200, blank=True, default="")
    event_date = models.DateTimeField(blank=True, null=True)
    event_location = models.CharField(max_length=200, blank=True, default="")
    audience = models.CharField(max_length=20, default="public")
    shared_post = models.ForeignKey(
        "self", null=True, blank=True, on_delete=models.SET_NULL, related_name="reposts"
    )
    shares_count = models.PositiveIntegerField(default=0)
    is_removed = models.BooleanField(default=False)
    removed_reason = models.CharField(max_length=255, blank=True, default="")
    removed_at = models.DateTimeField(null=True, blank=True)
    removed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="removed_posts",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.author.username}: {self.content[:50]}"

    def get_feeling(self):
        if self.feeling_emoji and self.feeling_label:
            return f"{self.feeling_emoji} {self.feeling_label}"
        return ""

    def get_event_text(self):
        if not self.event_title:
            return ""
        parts = [f"📅 {self.event_title}"]
        if self.event_date:
            parts.append(self.event_date.strftime("%b %d, %Y • %I:%M %p"))
        if self.event_location:
            parts.append(f"📍 {self.event_location}")
        return " · ".join(parts)


class PostLike(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="post_likes")
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="likes")
    reaction = models.CharField(max_length=20, default="like")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "post")

    def __str__(self):
        return f"{self.user.username} likes {self.post.id}"


class PostComment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="comments")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="post_comments")
    parent = models.ForeignKey("self", null=True, blank=True, on_delete=models.CASCADE, related_name="replies")
    content = models.TextField(max_length=1000)
    voice_note = models.FileField(upload_to="comment_voices/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.author.username} on {self.post_id}: {self.content[:30]}"


class CommentLike(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="comment_likes")
    comment = models.ForeignKey(PostComment, on_delete=models.CASCADE, related_name="likes")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "comment")

    def __str__(self):
        return f"{self.user.username} likes comment {self.comment_id}"


class SavedPost(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="saved_posts")
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="saved_by")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        unique_together = ("user", "post")

    def __str__(self):
        return f"{self.user.username} saved {self.post_id}"


class Notification(models.Model):
    TYPES = [
        ("friend_post", "Friend Post"),
        ("like", "Like"),
        ("comment", "Comment"),
        ("comment_like", "Comment Like"),
        ("comment_reply", "Comment Reply"),
        ("share", "Share"),
        ("save", "Save"),
        ("message", "Message"),
        ("friend_request", "Friend Request"),
        ("friend_accept", "Friend Accepted"),
        ("moderation", "Moderation Notice"),
    ]

    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications")
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="acted_notifications")
    notif_type = models.CharField(max_length=20, choices=TYPES, default="friend_post")
    post = models.ForeignKey(Post, on_delete=models.CASCADE, null=True, blank=True, related_name="notifications")
    message = models.CharField(max_length=255)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.actor.username} -> {self.recipient.username}: {self.notif_type}"


class CommunityGroup(models.Model):
    CATEGORIES = [
        ("department", "Department"),
        ("study", "Study"),
        ("tech", "Tech"),
        ("social", "Social"),
        ("sports", "Sports"),
    ]
    PRIVACY_CHOICES = [
        ("public", "Public"),
        ("private", "Private"),
    ]

    name = models.CharField(max_length=100)
    description = models.TextField(max_length=600, blank=True)
    category = models.CharField(max_length=20, choices=CATEGORIES, default="tech")
    privacy = models.CharField(max_length=10, choices=PRIVACY_CHOICES, default="public")
    cover_image = models.ImageField(upload_to="group_covers/", blank=True, null=True)
    cover_url = models.URLField(blank=True)
    cover_gradient = models.CharField(max_length=120, default="linear-gradient(135deg,#06351f,#0ea84a)")
    icon = models.CharField(max_length=40, default="users")
    creator = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="created_groups"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name

    def get_cover_url(self):
        if self.cover_image:
            return self.cover_image.url
        return self.cover_url or ""


class GroupMembership(models.Model):
    ROLES = [
        ("admin", "Admin"),
        ("member", "Member"),
    ]

    group = models.ForeignKey(CommunityGroup, on_delete=models.CASCADE, related_name="memberships")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="group_memberships")
    role = models.CharField(max_length=10, choices=ROLES, default="member")
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("group", "user")
        ordering = ["-joined_at"]

    def __str__(self):
        return f"{self.user.username} in {self.group.name} ({self.role})"


class GroupPost(models.Model):
    group = models.ForeignKey(CommunityGroup, on_delete=models.CASCADE, related_name="posts")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="group_posts")
    content = models.TextField(max_length=2000, blank=True)
    image = models.ImageField(upload_to="group_posts/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.author.username} in {self.group.name}: {self.content[:30]}"


class LibraryResource(models.Model):
    RESOURCE_TYPES = [
        ("pdf", "PDF"),
        ("document", "Document"),
        ("presentation", "Presentation"),
        ("video", "Video"),
        ("link", "External link"),
        ("other", "Other"),
    ]

    uploader = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="library_resources")
    title = models.CharField(max_length=180)
    description = models.TextField(max_length=1000, blank=True)
    category = models.CharField(max_length=80, blank=True)
    author = models.CharField(max_length=120, blank=True)
    resource_type = models.CharField(max_length=20, choices=RESOURCE_TYPES, default="pdf")
    file = models.FileField(upload_to="elibrary/", blank=True, null=True)
    external_url = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    downloads = models.PositiveIntegerField(default=0)
    is_removed = models.BooleanField(default=False)
    removed_reason = models.CharField(max_length=255, blank=True, default="")
    removed_at = models.DateTimeField(null=True, blank=True)
    removed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="removed_resources",
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title
