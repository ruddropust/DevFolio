from django.contrib.auth.models import User
from rest_framework import serializers

from .models import (
    Achievement, Category, Comment, ContactMessage, Education, Experience,
    Post, Profile, Project, Reference, Skill, Tag,
)


IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp")


def validate_upload(file, max_mb, extensions, label):
    if not file:
        return file
    if file.size > max_mb * 1024 * 1024:
        raise serializers.ValidationError(f"{label} must be {max_mb} MB or smaller.")
    if not file.name.lower().endswith(extensions):
        raise serializers.ValidationError(
            f"{label} must be one of: {', '.join(extensions)}."
        )
    return file


class ProfileSerializer(serializers.ModelSerializer):
    def validate_avatar(self, value):
        return validate_upload(value, 2, IMAGE_EXTENSIONS, "Avatar")

    def validate_resume(self, value):
        return validate_upload(value, 5, (".pdf",), "Resume")

    class Meta:
        model = Profile
        fields = "__all__"
        read_only_fields = ("id", "created_at", "updated_at")


class SkillSerializer(serializers.ModelSerializer):
    def validate_proficiency(self, value):
        if not 1 <= value <= 100:
            raise serializers.ValidationError("Proficiency must be between 1 and 100.")
        return value

    class Meta:
        model = Skill
        fields = "__all__"


class ExperienceSerializer(serializers.ModelSerializer):
    def validate(self, data):
        from django.utils import timezone

        start = data.get("start_date", getattr(self.instance, "start_date", None))
        end = data.get("end_date", getattr(self.instance, "end_date", None))
        current = data.get("is_current", getattr(self.instance, "is_current", False))
        if start and start > timezone.localdate():
            raise serializers.ValidationError({"start_date": "Start date cannot be in the future."})
        if current and end:
            raise serializers.ValidationError({"end_date": "End date must be empty for a current role."})
        if not current and not end:
            raise serializers.ValidationError({"end_date": "End date is required for a past role."})
        if start and end and end <= start:
            raise serializers.ValidationError({"end_date": "End date must be after start date."})
        return data

    class Meta:
        model = Experience
        fields = "__all__"


class EducationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Education
        fields = "__all__"


class AchievementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Achievement
        fields = "__all__"


class ReferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reference
        fields = "__all__"


class ProjectSerializer(serializers.ModelSerializer):
    tech_stack_details = SkillSerializer(source="tech_stack", many=True, read_only=True)

    def validate(self, data):
        # Project links are optional because the CV does not list repository or
        # deployment URLs for the projects. When a link is available it is
        # still surfaced by the client.
        return data

    def validate_cover_image(self, value):
        return validate_upload(value, 2, IMAGE_EXTENSIONS, "Cover image")

    class Meta:
        model = Project
        fields = "__all__"
        read_only_fields = ("slug", "created_at", "updated_at")


class CategorySerializer(serializers.ModelSerializer):
    posts_count = serializers.SerializerMethodField()

    def get_posts_count(self, obj):
        return obj.posts.filter(status="PUBLISHED").count()

    class Meta:
        model = Category
        fields = "__all__"
        read_only_fields = ("slug", "created_at", "updated_at")


class TagSerializer(serializers.ModelSerializer):
    posts_count = serializers.SerializerMethodField()

    def get_posts_count(self, obj):
        return obj.posts.filter(status="PUBLISHED").count()

    class Meta:
        model = Tag
        fields = "__all__"
        read_only_fields = ("slug", "created_at", "updated_at")


class PublicCommentSerializer(serializers.ModelSerializer):
    replies = serializers.SerializerMethodField()

    def get_replies(self, obj):
        replies = obj.replies.filter(is_approved=True).order_by("created_at")
        return PublicCommentSerializer(replies, many=True, context=self.context).data

    class Meta:
        model = Comment
        fields = ("id", "name", "website", "content", "created_at", "replies")


class CommentSerializer(serializers.ModelSerializer):
    post_title = serializers.CharField(source="post.title", read_only=True)

    def validate(self, data):
        content = data.get("content", getattr(self.instance, "content", ""))
        name = data.get("name", getattr(self.instance, "name", ""))
        if not 5 <= len(content) <= 1000:
            raise serializers.ValidationError({"content": "Comment must be 5-1000 characters."})
        if len(name.strip()) < 2:
            raise serializers.ValidationError({"name": "Name must be at least 2 characters."})
        parent = data.get("parent", getattr(self.instance, "parent", None))
        if parent and parent.parent_id:
            raise serializers.ValidationError({"parent": "Replies can only be one level deep."})
        return data

    class Meta:
        model = Comment
        fields = "__all__"
        read_only_fields = ("created_at",)


class PostSerializer(serializers.ModelSerializer):
    category_detail = CategorySerializer(source="category", read_only=True)
    tags_detail = TagSerializer(source="tags", many=True, read_only=True)
    author_name = serializers.CharField(source="author.username", read_only=True)
    likes_count = serializers.IntegerField(read_only=True)
    comments_count = serializers.IntegerField(read_only=True)
    is_liked = serializers.SerializerMethodField()
    related_posts = serializers.SerializerMethodField()

    def get_is_liked(self, obj):
        request = self.context.get("request")
        visitor_id = request.headers.get("X-Visitor-Id") if request else None
        return bool(visitor_id and obj.likes.filter(visitor_id=visitor_id).exists())

    def get_related_posts(self, obj):
        queryset = Post.objects.filter(
            category=obj.category, status="PUBLISHED",
        ).exclude(pk=obj.pk).order_by("-published_at")[:3]
        return PostCardSerializer(queryset, many=True, context=self.context).data

    def validate_title(self, value):
        if len(value.strip()) < 5:
            raise serializers.ValidationError("Title must be at least 5 characters.")
        return value

    def validate_cover_image(self, value):
        return validate_upload(value, 2, IMAGE_EXTENSIONS, "Cover image")

    def validate(self, data):
        status_value = data.get("status", getattr(self.instance, "status", "DRAFT"))
        content = data.get("content", getattr(self.instance, "content", ""))
        category = data.get("category", getattr(self.instance, "category", None))
        if status_value == "PUBLISHED" and (len(content) < 100 or not category):
            raise serializers.ValidationError(
                "A published post needs a category and at least 100 characters of content."
            )
        return data

    class Meta:
        model = Post
        fields = "__all__"
        read_only_fields = (
            "slug", "author", "published_at", "reading_time", "views_count",
            "likes_count", "comments_count", "created_at", "updated_at",
        )


class PostCardSerializer(PostSerializer):
    class Meta(PostSerializer.Meta):
        fields = (
            "id", "title", "slug", "excerpt", "cover_image", "category",
            "category_detail", "published_at", "reading_time", "views_count",
            "likes_count", "is_featured",
        )


class ContactMessageSerializer(serializers.ModelSerializer):
    def validate_message(self, value):
        if not 10 <= len(value) <= 2000:
            raise serializers.ValidationError("Message must be 10-2000 characters.")
        return value

    class Meta:
        model = ContactMessage
        fields = "__all__"
        read_only_fields = ("is_read", "created_at")


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username", "email")
