"""TF-IDF cosine semantic alignment between learner skills and role profiles."""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from app.models.role_profile import RoleProfile
from app.models.skill import Skill


def compute_semantic_alignment(
    skills_by_id: dict[str, Skill],
    proficiency: dict[str, dict],
    role: RoleProfile,
) -> float:
    """Compute TF-IDF cosine similarity between learner's skills and role profile."""
    learner_tokens: list[str] = []
    for sid, p in proficiency.items():
        skill = skills_by_id.get(sid)
        level = int(p.get("current_level", 0))
        if skill and level > 0:
            chunk = f"{skill.name} {skill.category} {skill.domain} {' '.join(skill.tags)}"
            learner_tokens.extend([chunk] * level)

    role_tokens: list[str] = [role.title, role.department, role.description]
    for req in role.requirements:
        skill = skills_by_id.get(req.skill_id)
        if skill:
            chunk = f"{skill.name} {skill.category} {skill.domain} {' '.join(skill.tags)}"
            role_tokens.extend([chunk] * max(1, req.required_level))

    if not learner_tokens or not role_tokens:
        return 0.0

    vectorizer = TfidfVectorizer(stop_words="english")
    matrix = vectorizer.fit_transform([" ".join(learner_tokens), " ".join(role_tokens)])
    score = float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0])
    return round(max(0.0, min(100.0, score * 100.0)), 1)
