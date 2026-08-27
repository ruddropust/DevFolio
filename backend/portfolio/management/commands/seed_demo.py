from datetime import date

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from portfolio.models import (
    Achievement, Category, Comment, ContactMessage, Education, Experience,
    Post, PostLike, Profile, Project, Reference, Skill, Tag,
)


class Command(BaseCommand):
    help = "Seed the portfolio with the CV-backed profile and project history."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Remove existing portfolio content before importing the CV data.",
        )

    def handle(self, *args, **options):
        if options["reset"]:
            self.reset_portfolio()

        owner, created = User.objects.get_or_create(
            username="owner",
            defaults={
                "email": "habibulislamruddro@gmail.com",
                "is_superuser": True,
                "is_staff": True,
            },
        )
        if created:
            owner.set_password("OwnerDemo123!")
            owner.save()

        Profile.objects.update_or_create(
            pk=1,
            defaults={
                "full_name": "Md Habibul Islam",
                "headline": "Junior Backend Developer (Python)",
                "bio": (
                    "Enthusiastic and detail-oriented aspiring Django developer with a strong "
                    "foundation in Python, Django, and REST APIs, FastAPI. Quick learner with "
                    "solid problem-solving and collaboration skills, eager to contribute to "
                    "building scalable, reliable web applications and grow in a professional "
                    "development environment."
                ),
                "email": "habibulislamruddro@gmail.com",
                "phone": "+880 1784337747",
                "location": "Dhaka, Bangladesh",
                "resume": "profile/Md_Habibul_Islam_CV_Django.pdf",
                "github_url": "https://github.com/ruddropust",
                "linkedin_url": "https://linkedin.com/in/ruddro-24l",
                "years_of_experience": 0,
                "is_available_for_hire": True,
            },
        )

        skill_data = [
            ("Python", "BACKEND", 96),
            ("Django", "BACKEND", 95),
            ("Django REST Framework", "BACKEND", 92),
            ("FastAPI", "BACKEND", 90),
            ("Pydantic", "BACKEND", 86),
            ("SQLAlchemy", "BACKEND", 84),
            ("Django ORM", "BACKEND", 84),
            ("WebSockets", "BACKEND", 80),
            ("JavaScript", "FRONTEND", 76),
            ("React", "FRONTEND", 76),
            ("HTML", "FRONTEND", 86),
            ("CSS", "FRONTEND", 84),
            ("Bootstrap", "FRONTEND", 84),
            ("Tailwind CSS", "FRONTEND", 78),
            ("PostgreSQL", "DATABASE", 84),
            ("MySQL", "DATABASE", 80),
            ("MongoDB", "DATABASE", 78),
            ("Git", "TOOLS", 86),
            ("Docker", "DEVOPS", 82),
            ("Redis", "DEVOPS", 78),
            ("Unit Testing", "TOOLS", 80),
            ("C", "TOOLS", 68),
            ("C++", "TOOLS", 68),
            ("Java", "TOOLS", 70),
            ("XML", "TOOLS", 68),
            ("Firebase", "TOOLS", 72),
            ("Requests / HTTPX", "TOOLS", 78),
            ("Scikit-learn", "TOOLS", 72),
            ("PyTorch", "TOOLS", 70),
            ("TensorFlow", "TOOLS", 70),
            ("NumPy", "TOOLS", 74),
            ("Pandas", "TOOLS", 74),
            ("Matplotlib", "TOOLS", 70),
            ("Seaborn", "TOOLS", 70),
        ]
        skills = {}
        for order, (name, category, proficiency) in enumerate(skill_data):
            skill, _ = Skill.objects.update_or_create(
                name=name,
                defaults={
                    "category": category,
                    "proficiency": proficiency,
                    "display_order": order,
                    "is_featured": proficiency >= 80,
                },
            )
            skills[name] = skill

        Experience.objects.update_or_create(
            company="Offshore Staffing Solutions LTD (OSSBD)",
            role="Junior Backend Developer (Python)",
            defaults={
                "employment_type": "FULL_TIME",
                "location": "Mirpur-11, Dhaka",
                "start_date": date(2026, 2, 1),
                "end_date": None,
                "is_current": True,
                "description": (
                    "Developing and maintaining backend systems using Python, Django, and "
                    "FastAPI. Worked with Docker, Redis, and pytest for containerization, "
                    "caching, and testing. Built RESTful APIs, managed databases, and "
                    "optimized server-side performance for scalable, reliable applications."
                ),
                "display_order": 0,
            },
        )

        education_data = [
            {
                "institution": "Pabna University of Science and Technology",
                "degree": "M.Sc Engineering",
                "field_of_study": "Computer Science and Engineering",
                "start_year": 2026,
                "end_year": None,
                "grade": "In progress",
            },
            {
                "institution": "Pabna University of Science and Technology",
                "degree": "B.Sc Engineering",
                "field_of_study": "Computer Science and Engineering",
                "start_year": 2020,
                "end_year": 2025,
                "grade": "3.41/4.00",
            },
            {
                "institution": "Govt. Edward College",
                "degree": "Higher Secondary School Certificate",
                "field_of_study": "Science",
                "start_year": 2016,
                "end_year": 2019,
                "grade": "5.00/5.00",
            },
            {
                "institution": "Doribhawdanga High School",
                "degree": "Secondary School Certificate",
                "field_of_study": "Science",
                "start_year": 2014,
                "end_year": 2016,
                "grade": "5.00/5.00",
            },
        ]
        for item in education_data:
            Education.objects.update_or_create(
                institution=item["institution"],
                degree=item["degree"],
                defaults=item,
            )

        project_data = [
            {
                "title": "Grocery-Backend (POS System)",
                "summary": "Industry-level POS backend built with FastAPI, PostgreSQL, Pydantic and SQLAlchemy.",
                "description": "An industry-level web app based on FastAPI, PostgreSQL, Pydantic, and SQLAlchemy.",
                "category": "API",
                "year": 2025,
                "tech": ["FastAPI", "PostgreSQL", "Pydantic", "SQLAlchemy"],
            },
            {
                "title": "E-commerce Application",
                "summary": "Django e-commerce application with REST APIs, product discovery, checkout and payments.",
                "description": (
                    "A web app based on Django, REST API, MongoDB, HTML, CSS, and Bootstrap. "
                    "Functionality includes cart, search, authentication, product view, buying, "
                    "and payment system integration with token-based and Stripe payments."
                ),
                "category": "WEB",
                "year": 2025,
                "tech": ["Django", "Django REST Framework", "MongoDB", "HTML", "CSS", "Bootstrap"],
            },
            {
                "title": "Notebook",
                "summary": "A personal notes application with authentication and user-owned CRUD workflows.",
                "description": (
                    "A web app based on Django, REST API, MongoDB, HTML, CSS, and Bootstrap. "
                    "Functionality includes authentication and user-based add, delete, and update notes."
                ),
                "category": "WEB",
                "year": 2025,
                "tech": ["Django", "Django REST Framework", "MongoDB", "HTML", "CSS", "Bootstrap"],
            },
            {
                "title": "Blog Application",
                "summary": "Role-aware Django blog with JWT authentication and separate user, editor and manager workflows.",
                "description": (
                    "A web app based on Django, REST API, SQL, HTML, CSS, and Bootstrap. "
                    "Users can view blogs and comment; editors perform CRUD operations on blogs; "
                    "and managers can CRUD blogs and add, update, or delete editors. JWT authentication "
                    "protects the application."
                ),
                "category": "WEB",
                "year": 2026,
                "tech": ["Django", "Django REST Framework", "HTML", "CSS", "Bootstrap"],
            },
            {
                "title": "Real-Time Chat App",
                "summary": "Django and React chat application with WebSockets, Redis and role-based access control.",
                "description": (
                    "Built a real-time chat app with Django, React, and WebSockets. Implemented Django "
                    "Channels, Redis message brokering, token-based authentication, message persistence, "
                    "online and typing indicators, and role-based access control."
                ),
                "category": "WEB",
                "year": 2026,
                "tech": ["Django", "React", "WebSockets", "Redis"],
            },
            {
                "title": "Music Recommendation App",
                "summary": "A web-based music application system inspired by Shopify.",
                "description": "A web-based music application system like Shopify.",
                "category": "ML",
                "year": 2025,
                "tech": [],
            },
            {
                "title": "Real-time Facial Expression Recognition",
                "summary": "Real-time facial emotion recognition using CNN and YOLO V3 across seven expressions.",
                "description": (
                    "A real-time facial emotion recognition system using CNN and YOLO V3. It can identify "
                    "seven facial expressions: happy, sad, angry, disgusted, neutral, fearful, and surprised."
                ),
                "category": "ML",
                "year": 2025,
                "tech": ["PyTorch", "TensorFlow", "Scikit-learn"],
            },
            {
                "title": "Student Management System",
                "summary": "Android application for maintaining student activity with Java, XML and Firebase.",
                "description": "An Android application to maintain student activity using Java, XML, and Firebase.",
                "category": "MOBILE",
                "year": 2023,
                "tech": ["Java", "XML", "Firebase"],
            },
        ]
        for order, item in enumerate(project_data):
            project, _ = Project.objects.update_or_create(
                title=item["title"],
                defaults={
                    "summary": item["summary"],
                    "description": item["description"],
                    "category": item["category"],
                    "live_url": "",
                    "github_url": "",
                    "is_featured": order < 3,
                    "completed_date": date(item["year"], 12, 31),
                    "display_order": order,
                },
            )
            project.tech_stack.set([skills[name] for name in item["tech"] if name in skills])

        achievements = [
            ("Django Full-Stack Course by Ostad", "TRAINING", None),
            ("Python for Everybody by Udemy", "TRAINING", None),
            ("Supervised Machine Learning: Regression and Classification by Andrew Ng", "TRAINING", None),
            ("KYAU National Hackathon", "AWARD", 2023),
            ("Intra-University Programming Contest — 1st Runner-up", "AWARD", 2023),
            ("Python Programming Trainer under Bangladesh ICT Division", "AWARD", 2024),
            ("Total Publications: 7 (3 more submitted)", "PUBLICATION", None),
        ]
        for order, (title, category, year) in enumerate(achievements):
            Achievement.objects.update_or_create(
                title=title,
                defaults={"category": category, "year": year, "display_order": order},
            )

        references = [
            {
                "name": "Dr. Md. Abdur Rahim",
                "role": "Professor, Department of Computer Science and Engineering",
                "organization": "Pabna University of Science and Technology",
                "location": "Pabna, Bangladesh",
                "phone": "+880 1728548300",
                "email": "rahim@pust.ac.bd",
                "display_order": 0,
            },
            {
                "name": "Nitun Kumar Podder",
                "role": "Lecturer, Department of Computer Science and Engineering",
                "organization": "Pabna University of Science and Technology",
                "location": "Pabna, Bangladesh",
                "phone": "01720543366",
                "email": "nituncse@gmail.com",
                "display_order": 1,
            },
        ]
        for item in references:
            Reference.objects.update_or_create(name=item["name"], defaults=item)

        self.stdout.write(self.style.SUCCESS(
            "CV-backed portfolio ready. Owner login: owner / OwnerDemo123!"
        ))

    @staticmethod
    def reset_portfolio():
        Comment.objects.all().delete()
        PostLike.objects.all().delete()
        Post.objects.all().delete()
        ContactMessage.objects.all().delete()
        Project.objects.all().delete()
        Achievement.objects.all().delete()
        Reference.objects.all().delete()
        Experience.objects.all().delete()
        Education.objects.all().delete()
        Skill.objects.all().delete()
        Category.objects.all().delete()
        Tag.objects.all().delete()
