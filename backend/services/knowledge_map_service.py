from typing import Dict, Any, List

class KnowledgeMapService:
    def __init__(self):
        self.maps = {
            "Physics": {
                "nodes": [
                    {"id": "phy_1", "label": "Kinematics & Motion", "level": 1, "status": "completed"},
                    {"id": "phy_2", "label": "Concept of Force & Inertia", "level": 2, "status": "completed"},
                    {"id": "phy_3", "label": "Newton's Laws of Motion", "level": 3, "status": "in_progress"},
                    {"id": "phy_4", "label": "Work, Energy & Power", "level": 4, "status": "locked"},
                    {"id": "phy_5", "label": "Momentum Conservation", "level": 4, "status": "locked"},
                    {"id": "phy_6", "label": "Rotational Dynamics", "level": 5, "status": "locked"}
                ],
                "edges": [
                    {"from": "phy_1", "to": "phy_2"},
                    {"from": "phy_2", "to": "phy_3"},
                    {"from": "phy_3", "to": "phy_4"},
                    {"from": "phy_3", "to": "phy_5"},
                    {"from": "phy_4", "to": "phy_6"}
                ],
                "prerequisites": {
                    "Newton's Laws of Motion": ["Kinematics & Motion", "Concept of Force & Inertia"],
                    "Work, Energy & Power": ["Newton's Laws of Motion"],
                    "Momentum Conservation": ["Newton's Laws of Motion"]
                }
            },
            "Mathematics": {
                "nodes": [
                    {"id": "mat_1", "label": "Algebraic Expressions", "level": 1, "status": "completed"},
                    {"id": "mat_2", "label": "Functions & Graphs", "level": 2, "status": "completed"},
                    {"id": "mat_3", "label": "Limits & Continuity", "level": 3, "status": "completed"},
                    {"id": "mat_4", "label": "Differential Calculus (Derivatives)", "level": 4, "status": "in_progress"},
                    {"id": "mat_5", "label": "Applications of Derivatives", "level": 5, "status": "locked"},
                    {"id": "mat_6", "label": "Integral Calculus", "level": 5, "status": "locked"}
                ],
                "edges": [
                    {"from": "mat_1", "to": "mat_2"},
                    {"from": "mat_2", "to": "mat_3"},
                    {"from": "mat_3", "to": "mat_4"},
                    {"from": "mat_4", "to": "mat_5"},
                    {"from": "mat_4", "to": "mat_6"}
                ],
                "prerequisites": {
                    "Differential Calculus (Derivatives)": ["Functions & Graphs", "Limits & Continuity"],
                    "Integral Calculus": ["Differential Calculus (Derivatives)"]
                }
            },
            "Computer Science": {
                "nodes": [
                    {"id": "cs_1", "label": "Programming Fundamentals & Variables", "level": 1, "status": "completed"},
                    {"id": "cs_2", "label": "Arrays & Linear Collections", "level": 2, "status": "completed"},
                    {"id": "cs_3", "label": "Sorting Algorithms (Bubble & Merge)", "level": 3, "status": "in_progress"},
                    {"id": "cs_4", "label": "Binary Search Trees", "level": 4, "status": "locked"},
                    {"id": "cs_5", "label": "Graphs & Dynamic Programming", "level": 5, "status": "locked"}
                ],
                "edges": [
                    {"from": "cs_1", "to": "cs_2"},
                    {"from": "cs_2", "to": "cs_3"},
                    {"from": "cs_3", "to": "cs_4"},
                    {"from": "cs_4", "to": "cs_5"}
                ],
                "prerequisites": {
                    "Sorting Algorithms (Bubble & Merge)": ["Arrays & Linear Collections"],
                    "Binary Search Trees": ["Sorting Algorithms (Bubble & Merge)"]
                }
            }
        }

    def get_map(self, subject: str = "Physics") -> Dict[str, Any]:
        return self.maps.get(subject, self.maps["Physics"])

    def check_prerequisites(self, topic: str, subject: str) -> List[str]:
        subj_map = self.maps.get(subject, {})
        prereqs = subj_map.get("prerequisites", {})
        for key, p_list in prereqs.items():
            if key.lower() in topic.lower() or topic.lower() in key.lower():
                return p_list
        return []

knowledge_map_service = KnowledgeMapService()
