from django.urls import path
from . import views

app_name = "administration"
urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("suspended/", views.suspended_checkpoint, name="suspended_checkpoint"),
    path("api/stats/", views.api_stats, name="api_stats"),
    path("api/users/", views.api_users, name="api_users"),
    path("api/users/<int:user_id>/action/", views.api_user_action, name="api_user_action"),
    path("api/appeals/", views.api_appeals, name="api_appeals"),
    path("api/appeals/<int:appeal_id>/action/", views.api_appeal_action, name="api_appeal_action"),
    path("api/posts/", views.api_posts, name="api_posts"),
    path("api/posts/<int:post_id>/action/", views.api_post_action, name="api_post_action"),
    path("api/products/", views.api_products, name="api_products"),
    path("api/products/<int:product_id>/action/", views.api_product_action, name="api_product_action"),
    path("api/resources/", views.api_resources, name="api_resources"),
    path("api/resources/<int:resource_id>/action/", views.api_resource_action, name="api_resource_action"),
    path("api/community/", views.api_community, name="api_community"),
    path("api/stories/<int:story_id>/delete/", views.api_delete_story, name="api_delete_story"),
    path("api/groups/<int:group_id>/delete/", views.api_delete_group, name="api_delete_group"),
    path("api/logs/", views.api_logs, name="api_logs"),
    path("api/tickets/", views.api_tickets, name="api_tickets"),
    path("api/tickets/<int:ticket_id>/action/", views.api_ticket_action, name="api_ticket_action"),
]
