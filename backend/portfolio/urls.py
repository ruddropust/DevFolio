from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AchievementViewSet, CategoryViewSet, CommentViewSet, ContactViewSet,
    EducationViewSet, ExperienceViewSet, PostViewSet, ProfileView,
    ProjectViewSet, ReferenceViewSet, SkillViewSet, TagViewSet,
    change_password_view, dashboard_stats, login_view, logout_view, me_view,
    refresh_view,
)

router = DefaultRouter()
router.register("skills", SkillViewSet)
router.register("experiences", ExperienceViewSet)
router.register("education", EducationViewSet)
router.register("achievements", AchievementViewSet)
router.register("references", ReferenceViewSet)
router.register("projects", ProjectViewSet)
router.register("categories", CategoryViewSet)
router.register("tags", TagViewSet)
router.register("posts", PostViewSet, basename="post")
router.register("comments", CommentViewSet)
router.register("contact", ContactViewSet)

urlpatterns = [
    path("profile/", ProfileView.as_view(), name="profile"),
    path("auth/login/", login_view, name="login"),
    path("auth/refresh/", refresh_view, name="refresh"),
    path("auth/logout/", logout_view, name="logout"),
    path("auth/me/", me_view, name="me"),
    path("auth/change-password/", change_password_view, name="change-password"),
    path("dashboard/stats/", dashboard_stats, name="dashboard-stats"),
    path("", include(router.urls)),
]
