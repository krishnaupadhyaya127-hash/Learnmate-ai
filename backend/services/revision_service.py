import uuid
from datetime import datetime, timedelta, timezone
from typing import Dict, Any, List
from backend.database import get_connection

class RevisionService:
    def get_revision_recommendations(self, user_id: str) -> List[Dict[str, Any]]:
        conn = get_connection()
        cursor = conn.cursor()

        # Check topics where mastery < 65 or misconceptions exist
        cursor.execute("""
        SELECT topic, subject, mastery_score, status, last_assessed
        FROM concept_mastery
        WHERE user_id = ? AND mastery_score < 70
        ORDER BY mastery_score ASC
        """, (user_id,))
        weak_topics = cursor.fetchall()

        recommendations = []
        now = datetime.now(timezone.utc)

        for row in weak_topics:
            topic = row["topic"]
            subject = row["subject"]
            score = row["mastery_score"]

            recommendations.append({
                "id": str(uuid.uuid4()),
                "topic": topic,
                "subject": subject,
                "urgency": "High" if score < 50 else "Medium",
                "currentMastery": score,
                "recommendedAction": "10-minute visual refresher & real-world practice",
                "encouragingMessage": f"You made great efforts on '{topic}'! A quick 5-minute review today will permanently lock this into your long-term memory.",
                "scheduledDate": (now + timedelta(days=1)).strftime("%Y-%m-%d")
            })

        # If no weak topics recorded yet, provide thoughtful initial practice recommendations
        if not recommendations:
            recommendations = [
                {
                    "id": "rev-1",
                    "topic": "Newton's Third Law Action-Reaction Pairs",
                    "subject": "Physics",
                    "urgency": "Recommended Today",
                    "currentMastery": 55,
                    "recommendedAction": "Review why action and reaction forces act on different bodies",
                    "encouragingMessage": "Let's reinforce why action and reaction never cancel each other out with a fun skateboard example!",
                    "scheduledDate": now.strftime("%Y-%m-%d")
                },
                {
                    "id": "rev-2",
                    "topic": "Calculus Tangent Secant Limits",
                    "subject": "Mathematics",
                    "urgency": "Scheduled in 2 Days",
                    "currentMastery": 70,
                    "recommendedAction": "Interactive slider graph practice",
                    "encouragingMessage": "Ready to test finding the slope when Δx reaches zero?",
                    "scheduledDate": (now + timedelta(days=2)).strftime("%Y-%m-%d")
                }
            ]

        conn.close()
        return recommendations

revision_service = RevisionService()
