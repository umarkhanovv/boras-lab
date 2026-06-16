"""Seed the ``skills`` table with a predefined list of skills.

Run with ``python -m scripts.seed_skills``. The script is idempotent – it uses
``ON CONFLICT DO NOTHING`` so repeated executions do not create duplicate rows.
"""

import uuid
import sys
from pathlib import Path

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

# Insert your skill definitions below – each entry is (name, category, slug)
SKILLS = [
    # Languages
    ("Python", "Languages", "python"),
    ("JavaScript", "Languages", "javascript"),
    ("TypeScript", "Languages", "typescript"),
    ("Java", "Languages", "java"),
    ("Go", "Languages", "go"),
    ("Rust", "Languages", "rust"),
    ("C++", "Languages", "cpp"),
    ("C#", "Languages", "csharp"),
    ("PHP", "Languages", "php"),
    ("Swift", "Languages", "swift"),
    ("Kotlin", "Languages", "kotlin"),
    ("Ruby", "Languages", "ruby"),
    # Frontend
    ("React", "Frontend", "react"),
    ("Vue.js", "Frontend", "vue"),
    ("Angular", "Frontend", "angular"),
    ("Next.js", "Frontend", "nextjs"),
    ("Nuxt.js", "Frontend", "nuxtjs"),
    ("Svelte", "Frontend", "svelte"),
    ("HTML/CSS", "Frontend", "html-css"),
    ("Tailwind CSS", "Frontend", "tailwindcss"),
    # Backend
    ("FastAPI", "Backend", "fastapi"),
    ("Django", "Backend", "django"),
    ("Node.js", "Backend", "nodejs"),
    ("Express.js", "Backend", "expressjs"),
    ("Spring Boot", "Backend", "springboot"),
    ("Laravel", "Backend", "laravel"),
    ("Ruby on Rails", "Backend", "rails"),
    ("NestJS", "Backend", "nestjs"),
    # Databases
    ("PostgreSQL", "Databases", "postgresql"),
    ("MySQL", "Databases", "mysql"),
    ("MongoDB", "Databases", "mongodb"),
    ("Redis", "Databases", "redis"),
    ("Elasticsearch", "Databases", "elasticsearch"),
    ("SQLite", "Databases", "sqlite"),
    # DevOps
    ("Docker", "DevOps", "docker"),
    ("Kubernetes", "DevOps", "kubernetes"),
    ("AWS", "DevOps", "aws"),
    ("GCP", "DevOps", "gcp"),
    ("Azure", "DevOps", "azure"),
    ("CI/CD", "DevOps", "cicd"),
    ("Terraform", "DevOps", "terraform"),
    ("Nginx", "DevOps", "nginx"),
    # Mobile
    ("React Native", "Mobile", "react-native"),
    ("Flutter", "Mobile", "flutter"),
    ("iOS", "Mobile", "ios"),
    ("Android", "Mobile", "android"),
    # Tools
    ("Git", "Tools", "git"),
    ("GraphQL", "Tools", "graphql"),
    ("REST API", "Tools", "rest-api"),
    ("WebSockets", "Tools", "websockets"),
    ("Celery", "Tools", "celery"),
    ("RabbitMQ", "Tools", "rabbitmq"),
]


async def main() -> None:
    # Load settings to obtain the database URL.
    sys.path.append(str(Path(__file__).resolve().parents[2]))  # add project root to PYTHONPATH
    from app.core.config import get_settings

    settings = get_settings()
    engine = create_async_engine(settings.DATABASE_URL, future=True)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as session:
        # Build insert statements for each skill.
        stmt = insert(sa.table("skills")).values([
            {"id": uuid.uuid4(), "name": name, "category": cat, "slug": slug}
            for name, cat, slug in SKILLS
        ])
        stmt = stmt.on_conflict_do_nothing(index_elements=["slug"])
        await session.execute(stmt)
        await session.commit()
        print(f"Inserted {len(SKILLS)} skills (idempotent).")

if __name__ == "__main__":
    asyncio.run(main())
