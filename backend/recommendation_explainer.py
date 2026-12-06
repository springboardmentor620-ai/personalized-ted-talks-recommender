from interest_analyzer import analyze_user_interests
from user_profile import get_user_profile


def explain_recommendation(user_id, talk):

    profile = get_user_profile(user_id)
    interests = analyze_user_interests(user_id)

    category_scores = interests.get("category_interests", {})
    tag_scores = interests.get("tag_interests", {})

    title = talk.get("title", "This TED Talk")
    categories = talk.get("categories", "Other")
    tags = talk.get("tags", "")

    similarity_score = float(talk.get("similarity_score", 0))
    personalization_score = float(
        talk.get("personalization_score", similarity_score)
    )

    reasons = []
    matched_interests = []

    # 1. Match user interests with talk categories
    if isinstance(categories, str):
        categories = categories.split("|")

    for category in categories:

        category = category.strip()

        if category_scores.get(category, 0) > 0:
            reasons.append(
                f"You have shown interest in {category}."
            )
            matched_interests.append(category)

    # 2. Match user interests with talk tags
    if isinstance(tags, str):
        tags = tags.split(",")

    for tag in tags:

        tag = tag.strip().lower()

        if tag_scores.get(tag, 0) > 0:
            reasons.append(
                f"You previously showed interest in {tag}."
            )
            matched_interests.append(tag)

    # 3. Match learning goal
    learning_goal = ""

    if profile:
        learning_goal = profile.get("learning_goal", "")

    if learning_goal:
        reasons.append(
            f"This recommendation supports your learning goal: {learning_goal}."
        )

    # 4. Add fallback explanation
    if not reasons:
        reasons.append(
            "This talk was selected because its content is relevant "
            "to your personalized search and learning profile."
        )

    # 5. Generate relevance level
    if personalization_score >= 0.75:
        relevance = "Highly Relevant"
    elif personalization_score >= 0.50:
        relevance = "Relevant"
    else:
        relevance = "Potentially Relevant"

    # 6. Return explanation
    return {
        "title": title,
        "relevance": relevance,
        "similarity_score": round(similarity_score, 4),
        "personalization_score": round(personalization_score, 4),
        "learning_goal": learning_goal,
        "matched_interests": list(dict.fromkeys(matched_interests)),
        "explanation": reasons
    }


def explain_recommendations(user_id, recommendations):

    explanations = []

    for talk in recommendations:

        explanation = explain_recommendation(user_id, talk)

        explanations.append(explanation)

    return {
        "status": "success",
        "user_id": user_id,
        "total_explanations": len(explanations),
        "explanations": explanations
    }