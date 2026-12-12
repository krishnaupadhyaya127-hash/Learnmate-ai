import re
from typing import Dict, Any, List, Optional
from backend.database import get_connection
from backend.services.document_service import document_service
from backend.services.translation_service import translation_service
from backend.services.rag_service import rag_service


class LanguageBridgeService:
    """
    Rebuilt Language Bridge Service:
    Extracts actual technical terms, definitions, and key points from the student's
    uploaded material / active lesson via Hybrid RAG and bridges them between their
    mother tongue and formal academic English. Zero static demo data.
    """

    def _resolve_source_with_citations(self, topic: str, user_id: str, document_id: Optional[str]):
        if document_id:
            rag_res = rag_service.retrieve(query=topic, user_id=user_id, document_id=document_id, top_k=5, include_system=True)
            if rag_res.get("contextText"):
                return rag_res["contextText"][:6000], rag_res.get("citations", [])
            doc = document_service.get_document(document_id, user_id=user_id)
            if doc and doc.get("extractedText"):
                return doc["extractedText"][:6000], []

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT document_id, content FROM lessons WHERE user_id = ? AND topic = ? ORDER BY created_at DESC LIMIT 1",
            (user_id, topic)
        )
        row = cursor.fetchone()
        conn.close()

        if row:
            if row["document_id"]:
                rag_res = rag_service.retrieve(query=topic, user_id=user_id, document_id=row["document_id"], top_k=5, include_system=True)
                if rag_res.get("contextText"):
                    return rag_res["contextText"][:6000], rag_res.get("citations", [])
                doc = document_service.get_document(row["document_id"], user_id=user_id)
                if doc and doc.get("extractedText"):
                    return doc["extractedText"][:6000], []
            if row["content"]:
                return row["content"][:6000], []

        rag_res = rag_service.retrieve(query=topic, user_id=user_id, top_k=4, include_system=False)
        if rag_res.get("hasRelevantContent"):
            return rag_res["contextText"][:6000], rag_res.get("citations", [])

        return "", []

    def _extract_terms_and_definitions(self, topic: str, source_text: str) -> List[Dict[str, str]]:
        """Extracts real technical terms and definitions from the uploaded text."""
        entries: List[Dict[str, str]] = []
        seen_terms = set()
        lines = [ln.strip() for ln in source_text.split("\n") if len(ln.strip()) > 12]

        for ln in lines:
            clean = re.sub(r'^(#+\s*|\-\s*|\*\s*|\d+[\.\)]\s*)', '', ln).replace("**", "").strip()
            if re.search(r'(\.jpeg|\.png|\.pdf|px\b)', clean, re.IGNORECASE):
                continue

            # Pattern 1: "Term: Explanation" or "Term - Explanation"
            m_colon = re.match(r'^([A-Za-z0-9\s/()\-]{3,40})\s*[:\-]\s+(.{12,220})$', clean)
            if m_colon:
                term = m_colon.group(1).strip()
                defn = m_colon.group(2).strip()
                if term.lower() not in seen_terms and len(term.split()) <= 5:
                    seen_terms.add(term.lower())
                    entries.append({"english": term, "definition": defn})
                    if len(entries) >= 5:
                        break
                    continue

            # Pattern 2: "<Term> is defined as / refers to / means / is a <Definition>"
            m_def = re.match(r'^([A-Z][A-Za-z0-9\s\-]{2,35}?)\s+(is defined as|refers to|means|is a|are)\s+(.{12,220})$', clean)
            if m_def:
                term = m_def.group(1).strip()
                defn = f"{m_def.group(2)} {m_def.group(3).strip()}"
                if term.lower() not in seen_terms and len(term.split()) <= 5:
                    seen_terms.add(term.lower())
                    entries.append({"english": term, "definition": defn})
                    if len(entries) >= 5:
                        break

        # Fallback to key concepts extracted from sentences if explicit colons/definitions were sparse
        if len(entries) < 3:
            sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+', " ".join(lines)) if len(s.strip()) > 20]
            for s in sentences:
                clean_s = re.sub(r'^(#+\s*|\-\s*)', '', s).replace("**", "").strip()
                words = [w.strip(".,;:()") for w in clean_s.split() if len(w) > 4 and w[0].isupper()]
                term = " ".join(words[:2]) if words else topic[:30]
                if term.lower() not in seen_terms:
                    seen_terms.add(term.lower())
                    entries.append({"english": term, "definition": clean_s[:180]})
                if len(entries) >= 5:
                    break

        if not entries:
            entries.append({
                "english": topic,
                "definition": f"Core academic concept and principles of {topic}."
            })

        return entries

    def get_bridge_data(
        self,
        topic: str,
        regional_lang: str,
        document_id: Optional[str] = None,
        user_id: str = "guest"
    ) -> Dict[str, Any]:
        """Builds a personalized Language Bridge directly from the student's uploaded material."""
        source_text, citations = self._resolve_source_with_citations(topic, user_id, document_id)

        if not source_text and (not topic or not topic.strip() or topic == "No Topic Selected"):
            return {
                "topic": topic,
                "regionalLanguage": regional_lang,
                "domain": "general",
                "requiresMaterial": True,
                "bilingualGlossary": [],
                "sentenceTemplates": [],
                "sources": [],
                "bridgePrompt": "Please upload your study notes or open a lesson first to build your personalized Language Bridge."
            }

        raw_entries = self._extract_terms_and_definitions(topic, source_text)
        bilingual_glossary: List[Dict[str, str]] = []

        bridge_prompt = f"You learned '{topic}' in your preferred language. Now practice expressing these exact concepts from your notes in clear academic English!"
        if regional_lang != "en":
            try:
                to_tr = [bridge_prompt]
                for item in raw_entries:
                    to_tr.append(item["english"])
                    to_tr.append(f"{item['english']} means {item['definition']}")
                tr_out = translation_service.translate_batch(to_tr, regional_lang)
                bridge_prompt = tr_out[0]
                for i, item in enumerate(raw_entries):
                    reg_term = tr_out[1 + i * 2]
                    reg_expl = tr_out[1 + i * 2 + 1]
                    bilingual_glossary.append({
                        "regional": f"{reg_term} — {reg_expl}",
                        "english": item["english"],
                        "definition": item["definition"]
                    })
            except Exception as e:
                print(f"Language bridge translation warning: {e}")
                for item in raw_entries:
                    bilingual_glossary.append({
                        "regional": f"{item['english']} ({item['definition']})",
                        "english": item["english"],
                        "definition": item["definition"]
                    })
        else:
            for item in raw_entries:
                bilingual_glossary.append({
                    "regional": f"{item['english']} — {item['definition']}",
                    "english": item["english"],
                    "definition": item["definition"]
                })

        first_term = raw_entries[0]["english"]
        first_def = raw_entries[0]["definition"]
        second_term = raw_entries[1]["english"] if len(raw_entries) > 1 else topic

        sentence_templates = [
            {
                "id": "template_1",
                "purpose": f"Formally defining {first_term} in academic English",
                "pattern": f"In {topic}, [Concept] is defined as [Formal Mechanism/Property].",
                "example": f"In {topic}, {first_term} {first_def[0].lower() + first_def[1:] if len(first_def) > 1 else first_def}"
            },
            {
                "id": "template_2",
                "purpose": f"Explaining how {second_term} connects to {topic}",
                "pattern": f"When analysing {topic}, [Component A] directly influences [Component B] because [Reason].",
                "example": f"When analysing {topic}, understanding {second_term} helps predict how the overall system behaves."
            },
            {
                "id": "template_3",
                "purpose": "Writing a high-scoring examination conclusion",
                "pattern": f"Therefore, {topic} plays a critical role by [Key Benefit / Application].",
                "example": f"Therefore, {topic} provides a structured foundation for solving both theoretical and real-world problems."
            }
        ]

        return {
            "topic": topic,
            "regionalLanguage": regional_lang,
            "domain": topic,
            "bilingualGlossary": bilingual_glossary,
            "sentenceTemplates": sentence_templates,
            "sources": citations,
            "bridgePrompt": bridge_prompt
        }


language_bridge_service = LanguageBridgeService()
