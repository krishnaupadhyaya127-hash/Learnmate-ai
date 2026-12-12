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

            # Retrieve RAG source context if available for this student's topic
            source_cites = []
            try:
                from backend.services.rag_service import rag_service
                rag_res = rag_service.retrieve(query=topic, user_id=user_id, top_k=2, include_system=False)
                source_cites = rag_res.get("citations", [])
            except Exception:
                pass

            recommendations.append({
                "id": str(uuid.uuid4()),
                "topic": topic,
                "subject": subject,
                "urgency": "High" if score < 50 else "Medium",
                "currentMastery": score,
                "recommendedAction": "10-minute visual refresher & real-world practice",
                "encouragingMessage": f"You made great efforts on '{topic}'! A quick 5-minute review today will permanently lock this into your long-term memory.",
                "sources": source_cites,
                "scheduledDate": (now + timedelta(days=1)).strftime("%Y-%m-%d")
            })

        conn.close()
        return recommendations

revision_service = RevisionService()
