from datetime import timedelta

from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.core.cache import cache
from django.db.models import Count, F, Q, Sum
from django.db.models.deletion import ProtectedError
from django.db.models.functions import TruncMonth
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from .models import (
    Achievement, Category, Comment, ContactMessage, Education, Experience,
    Post, PostLike, Profile, Project, Reference, Skill, Tag,
)
from .pagination import CommentsPagination, DefaultPagination, PostsPagination, ProjectsPagination
from .permissions import IsOwner, IsOwnerOrReadOnly
from .serializers import (
    AchievementSerializer, CategorySerializer, CommentSerializer,
    ContactMessageSerializer, EducationSerializer, ExperienceSerializer,
    PostSerializer, ProfileSerializer, ProjectSerializer,
    PublicCommentSerializer, ReferenceSerializer, SkillSerializer, TagSerializer,
    UserSerializer,
)
from .throttles import CommentThrottle, ContactThrottle, LikeThrottle


class ProfileView(APIView):
    def get_permissions(self):
        return [AllowAny()] if self.request.method == "GET" else [IsOwner()]

    def get(self, request):
        profile = Profile.objects.first()
        return Response(ProfileSerializer(profile, context={"request": request}).data if profile else {})

    def patch(self, request):
        profile, _ = Profile.objects.get_or_create(
            pk=1,
            defaults={
                "full_name": "Owner", "headline": "Developer", "bio": "",
                "email": "habibulislamruddro@gmail.com",
            },
        )
        serializer = ProfileSerializer(
            profile, data=request.data, partial=True, context={"request": request},
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class PublicOwnerViewSet(viewsets.ModelViewSet):
    permission_classes = [IsOwnerOrReadOnly]


class SkillViewSet(PublicOwnerViewSet):
    queryset = Skill.objects.all()
    serializer_class = SkillSerializer
    filterset_fields = ("category", "is_featured")
    search_fields = ("name", "category")
    ordering_fields = ("display_order", "proficiency", "name")


class ExperienceViewSet(PublicOwnerViewSet):
    queryset = Experience.objects.all()
    serializer_class = ExperienceSerializer
    ordering_fields = ("start_date", "display_order")


class EducationViewSet(PublicOwnerViewSet):
    queryset = Education.objects.all()
    serializer_class = EducationSerializer
    ordering_fields = ("start_year",)


class AchievementViewSet(PublicOwnerViewSet):
    queryset = Achievement.objects.all()
    serializer_class = AchievementSerializer
    filterset_fields = ("category", "year")
    search_fields = ("title", "description", "category")
    ordering_fields = ("display_order", "year", "title")


class ReferenceViewSet(PublicOwnerViewSet):
    queryset = Reference.objects.all()
    serializer_class = ReferenceSerializer
    search_fields = ("name", "role", "organization", "location")
    ordering_fields = ("display_order", "name")


class ProjectViewSet(PublicOwnerViewSet):
    queryset = Project.objects.prefetch_related("tech_stack").all()
    serializer_class = ProjectSerializer
    lookup_field = "slug"
    pagination_class = ProjectsPagination
    filterset_fields = ("category", "is_featured", "tech_stack")
    search_fields = ("title", "summary", "description")
    ordering_fields = ("completed_date", "display_order", "title")

    def get_queryset(self):
        queryset = super().get_queryset()
        tech = self.request.query_params.get("tech")
        if tech:
            queryset = queryset.filter(Q(tech_stack__id=tech) | Q(tech_stack__name__iexact=tech))
        return queryset.distinct().order_by("display_order", "-completed_date")


class CategoryViewSet(PublicOwnerViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    search_fields = ("name",)

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {"detail": "Category is in use by a post and cannot be deleted."},
                status=status.HTTP_400_BAD_REQUEST,
            )


class TagViewSet(PublicOwnerViewSet):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    search_fields = ("name",)


class PostViewSet(PublicOwnerViewSet):
    serializer_class = PostSerializer
    lookup_field = "slug"
    pagination_class = PostsPagination
    filterset_fields = ("is_featured",)
    search_fields = ("title", "excerpt", "content")
    ordering_fields = ("published_at", "views_count", "likes_count", "title")

    def get_queryset(self):
        queryset = Post.objects.select_related("category", "author").prefetch_related("tags").annotate(
            likes_count=Count("likes", distinct=True),
            comments_count=Count(
                "comments", filter=Q(comments__is_approved=True), distinct=True,
            ),
        )
        is_owner = bool(
            self.request.user and self.request.user.is_authenticated
            and self.request.user.is_superuser
        )
        requested_status = self.request.query_params.get("status")
        if not is_owner:
            queryset = queryset.filter(status="PUBLISHED")
        elif requested_status in ("DRAFT", "PUBLISHED"):
            queryset = queryset.filter(status=requested_status)
        category = self.request.query_params.get("category")
        tag = self.request.query_params.get("tag")
        if category:
            queryset = queryset.filter(category__slug=category)
        if tag:
            queryset = queryset.filter(tags__slug=tag)
        return queryset.distinct().order_by("-published_at", "-created_at")

    def get_throttles(self):
        if self.action == "like":
            return [LikeThrottle()]
        if self.action == "comments" and self.request.method == "POST":
            return [CommentThrottle()]
        return super().get_throttles()

    def retrieve(self, request, *args, **kwargs):
        post = self.get_object()
        visitor_id = (
            request.headers.get("X-Visitor-Id")
            or request.META.get("REMOTE_ADDR", "anonymous")
        )
        cache_key = f"post-view:{post.pk}:{visitor_id}"
        if not cache.get(cache_key):
            Post.objects.filter(pk=post.pk).update(views_count=F("views_count") + 1)
            cache.set(cache_key, True, timeout=1800)
        post.refresh_from_db()
        serializer = self.get_serializer(post)
        return Response(serializer.data)

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    @action(detail=True, methods=["post"], permission_classes=[AllowAny])
    def like(self, request, slug=None):
        visitor_id = request.headers.get("X-Visitor-Id")
        if not visitor_id:
            return Response(
                {"detail": "X-Visitor-Id header is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        post = self.get_object()
        like, created = PostLike.objects.get_or_create(
            post=post,
            visitor_id=visitor_id,
            defaults={"ip_address": request.META.get("REMOTE_ADDR")},
        )
        if not created:
            like.delete()
        return Response({"liked": created, "likes_count": post.likes.count()})

    @action(detail=True, methods=["get", "post"], permission_classes=[AllowAny])
    def comments(self, request, slug=None):
        post = self.get_object()
        if request.method == "GET":
            roots = Comment.objects.filter(
                post=post, is_approved=True, parent__isnull=True,
            ).order_by("-created_at")
            return Response(PublicCommentSerializer(roots, many=True).data)
        payload = request.data.copy()
        payload["post"] = post.pk
        serializer = CommentSerializer(data=payload)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {"message": "Your comment is awaiting approval."},
            status=status.HTTP_201_CREATED,
        )


class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.select_related("post").order_by("is_approved", "-created_at")
    serializer_class = CommentSerializer
    permission_classes = [IsOwner]
    pagination_class = CommentsPagination
    filterset_fields = ("is_approved", "post")


class ContactViewSet(viewsets.ModelViewSet):
    queryset = ContactMessage.objects.order_by("is_read", "-created_at")
    serializer_class = ContactMessageSerializer
    pagination_class = DefaultPagination
    filterset_fields = ("is_read",)

    def get_permissions(self):
        return [AllowAny()] if self.action == "create" else [IsOwner()]

    def get_throttles(self):
        return [ContactThrottle()] if self.action == "create" else super().get_throttles()


@api_view(["POST"])
@permission_classes([AllowAny])
def login_view(request):
    user = authenticate(
        username=request.data.get("username", ""),
        password=request.data.get("password", ""),
    )
    if not user or not user.is_superuser:
        return Response(
            {"detail": "Invalid credentials."},
            status=status.HTTP_401_UNAUTHORIZED,
        )
    refresh = RefreshToken.for_user(user)
    return Response({
        "access": str(refresh.access_token),
        "refresh": str(refresh),
        "user": UserSerializer(user).data,
    })


@api_view(["POST"])
@permission_classes([AllowAny])
def refresh_view(request):
    try:
        token = RefreshToken(request.data.get("refresh"))
        return Response({"access": str(token.access_token)})
    except (TokenError, TypeError):
        return Response(
            {"detail": "Invalid refresh token."},
            status=status.HTTP_401_UNAUTHORIZED,
        )


@api_view(["POST"])
@permission_classes([IsOwner])
def logout_view(request):
    try:
        RefreshToken(request.data.get("refresh")).blacklist()
    except (TokenError, TypeError):
        pass
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(["GET"])
@permission_classes([IsOwner])
def me_view(request):
    return Response(UserSerializer(request.user).data)


@api_view(["POST"])
@permission_classes([IsOwner])
def change_password_view(request):
    if not request.user.check_password(request.data.get("old_password", "")):
        return Response(
            {"old_password": ["Current password is incorrect."]},
            status=status.HTTP_400_BAD_REQUEST,
        )
    new_password = request.data.get("new_password", "")
    try:
        validate_password(new_password, request.user)
    except Exception as exc:
        raise ValidationError({"new_password": list(exc.messages)}) from exc
    request.user.set_password(new_password)
    request.user.save()
    return Response({"message": "Password updated."})


@api_view(["GET"])
@permission_classes([IsOwner])
def dashboard_stats(request):
    published = Post.objects.filter(status="PUBLISHED")
    six_months = timezone.now() - timedelta(days=180)
    monthly = Post.objects.filter(
        status="PUBLISHED", published_at__gte=six_months,
    ).annotate(month=TruncMonth("published_at")).values("month").annotate(
        count=Count("id"),
    ).order_by("month")
    top_posts = Post.objects.filter(status="PUBLISHED").annotate(
        likes_total=Count("likes", distinct=True),
    ).order_by("-views_count")[:5]
    recent = Comment.objects.select_related("post").order_by("-created_at")[:5]
    return Response({
        "total_posts": Post.objects.count(),
        "published_posts": published.count(),
        "draft_posts": Post.objects.filter(status="DRAFT").count(),
        "total_projects": Project.objects.count(),
        "total_skills": Skill.objects.count(),
        "total_achievements": Achievement.objects.count(),
        "total_references": Reference.objects.count(),
        "total_comments": Comment.objects.count(),
        "pending_comments": Comment.objects.filter(is_approved=False).count(),
        "total_likes": PostLike.objects.count(),
        "total_views": Post.objects.aggregate(total=Sum("views_count"))["total"] or 0,
        "unread_messages": ContactMessage.objects.filter(is_read=False).count(),
        "top_posts": [{
            "title": post.title, "slug": post.slug,
            "views": post.views_count, "likes": post.likes_total,
        } for post in top_posts],
        "recent_comments": [{
            "id": item.id, "name": item.name, "post": item.post.title,
            "content": item.content, "is_approved": item.is_approved,
            "created_at": item.created_at,
        } for item in recent],
        "posts_per_month": [{
            "month": row["month"].strftime("%Y-%m"), "count": row["count"],
        } for row in monthly],
    })
