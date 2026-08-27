import math
import re

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone
from django.utils.text import slugify


def upload_path(instance, filename):
    return f"{instance.__class__.__name__.lower()}/{filename}"


class Timestamped(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Profile(Timestamped):
    full_name = models.CharField(max_length=160)
    headline = models.CharField(max_length=200)
    bio = models.TextField()
    email = models.EmailField()
    phone = models.CharField(max_length=40, blank=True)
    location = models.CharField(max_length=120, blank=True)
    avatar = models.ImageField(upload_to=upload_path, blank=True, null=True)
    resume = models.FileField(upload_to=upload_path, blank=True, null=True)
    github_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    x_url = models.URLField(blank=True)
    website_url = models.URLField(blank=True)
    years_of_experience = models.PositiveIntegerField(default=0)
    is_available_for_hire = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    def __str__(self):
        return self.full_name


class Skill(Timestamped):
    CATEGORIES = [(x, x.replace("_", " ").title()) for x in (
        "FRONTEND", "BACKEND", "DATABASE", "DEVOPS", "TOOLS", "SOFT_SKILL",
    )]
    name = models.CharField(max_length=100, unique=True)
    category = models.CharField(max_length=20, choices=CATEGORIES)
    proficiency = models.PositiveIntegerField(default=50)
    icon = models.CharField(max_length=120, blank=True)
    display_order = models.IntegerField(default=0)
    is_featured = models.BooleanField(default=False)

    class Meta:
        ordering = ["display_order", "name"]

    def __str__(self):
        return self.name


class Experience(Timestamped):
    EMPLOYMENT = [(x, x.replace("_", " ").title()) for x in (
        "FULL_TIME", "PART_TIME", "INTERNSHIP", "FREELANCE", "CONTRACT",
    )]
    company = models.CharField(max_length=160)
    role = models.CharField(max_length=160)
    employment_type = models.CharField(max_length=20, choices=EMPLOYMENT)
    location = models.CharField(max_length=120, blank=True)
    start_date = models.DateField()
    end_date = models.DateField(blank=True, null=True)
    is_current = models.BooleanField(default=False)
    description = models.TextField()
    company_url = models.URLField(blank=True)
    display_order = models.IntegerField(default=0)

    class Meta:
        ordering = ["-start_date", "display_order"]

    def __str__(self):
        return f"{self.role} at {self.company}"


class Education(Timestamped):
    institution = models.CharField(max_length=200)
    degree = models.CharField(max_length=160)
    field_of_study = models.CharField(max_length=160)
    start_year = models.PositiveIntegerField()
    end_year = models.PositiveIntegerField(blank=True, null=True)
    grade = models.CharField(max_length=80, blank=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["-start_year"]

    def __str__(self):
        return f"{self.degree}, {self.institution}"


class Achievement(Timestamped):
    CATEGORIES = [
        ("TRAINING", "Training"),
        ("AWARD", "Award"),
        ("PUBLICATION", "Publication"),
    ]
    title = models.CharField(max_length=240)
    category = models.CharField(max_length=20, choices=CATEGORIES)
    year = models.PositiveIntegerField(blank=True, null=True)
    description = models.TextField(blank=True)
    display_order = models.IntegerField(default=0)

    class Meta:
        ordering = ["category", "-year", "display_order", "title"]

    def __str__(self):
        return self.title


class Reference(Timestamped):
    name = models.CharField(max_length=160)
    role = models.CharField(max_length=200)
    organization = models.CharField(max_length=240)
    location = models.CharField(max_length=160, blank=True)
    phone = models.CharField(max_length=40, blank=True)
    email = models.EmailField(blank=True)
    display_order = models.IntegerField(default=0)

    class Meta:
        ordering = ["display_order", "name"]

    def __str__(self):
        return self.name


class Project(Timestamped):
    CATEGORIES = [(x, x.title()) for x in ("WEB", "MOBILE", "API", "ML", "OTHER")]
    title = models.CharField(max_length=200, unique=True)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    summary = models.CharField(max_length=200)
    description = models.TextField()
    cover_image = models.ImageField(upload_to=upload_path, blank=True, null=True)
    tech_stack = models.ManyToManyField(Skill, blank=True, related_name="projects")
    category = models.CharField(max_length=20, choices=CATEGORIES)
    live_url = models.URLField(blank=True)
    github_url = models.URLField(blank=True)
    is_featured = models.BooleanField(default=False)
    completed_date = models.DateField(blank=True, null=True)
    display_order = models.IntegerField(default=0)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    class Meta:
        ordering = ["display_order", "-completed_date"]

    def __str__(self):
        return self.title


class Category(Timestamped):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Tag(Timestamped):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)

    class Meta:
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Post(Timestamped):
    STATUS = [("DRAFT", "Draft"), ("PUBLISHED", "Published")]
    title = models.CharField(max_length=220)
    slug = models.SlugField(max_length=240, unique=True, blank=True)
    excerpt = models.CharField(max_length=300)
    content = models.TextField()
    cover_image = models.ImageField(upload_to=upload_path, blank=True, null=True)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="posts")
    tags = models.ManyToManyField(Tag, blank=True, related_name="posts")
    author = models.ForeignKey(User, on_delete=models.PROTECT, related_name="posts")
    status = models.CharField(max_length=12, choices=STATUS, default="DRAFT")
    published_at = models.DateTimeField(blank=True, null=True)
    views_count = models.PositiveIntegerField(default=0)
    reading_time = models.PositiveIntegerField(default=1)
    is_featured = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        if self.status == "PUBLISHED" and not self.published_at:
            self.published_at = timezone.now()
        words = len(re.findall(r"\w+", self.content or ""))
        self.reading_time = max(1, math.ceil(words / 200))
        super().save(*args, **kwargs)

    class Meta:
        ordering = ["-published_at", "-created_at"]

    def __str__(self):
        return self.title


class PostLike(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="likes")
    visitor_id = models.CharField(max_length=120)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(
            fields=["post", "visitor_id"], name="unique_post_visitor_like",
        )]


class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="comments")
    name = models.CharField(max_length=120)
    email = models.EmailField()
    website = models.URLField(blank=True)
    content = models.TextField()
    parent = models.ForeignKey(
        "self", on_delete=models.CASCADE, blank=True, null=True, related_name="replies",
    )
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} on {self.post}"


class ContactMessage(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.subject
