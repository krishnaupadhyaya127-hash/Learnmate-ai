from typing import Dict, Any, List

class LanguageBridgeService:
    def __init__(self):
        self.glossary = {
            "physics": {
                "kn": [
                    {"regional": "ಜಡತ್ವ (Jadatva)", "english": "Inertia", "definition": "The resistance of any physical object to any change in its velocity."},
                    {"regional": "ಬಲ (Bala)", "english": "Force", "definition": "An external push or pull that can alter a body's state of motion."},
                    {"regional": "ಸಂವೇಗ (Samvega)", "english": "Momentum", "definition": "The product of an object's mass and its velocity (p = mv)."},
                    {"regional": "ವೇಗೋತ್ಕರ್ಷ (Vegotkarsha)", "english": "Acceleration", "definition": "The rate of change of velocity per unit time."},
                    {"regional": "ದ್ರವ್ಯರಾಶಿ (Dravyaraashi)", "english": "Mass", "definition": "A quantitative measure of an object's inertia and matter."}
                ],
                "te": [
                    {"regional": "జడత్వం (Jadatvam)", "english": "Inertia", "definition": "Tendency of an object to resist changes in its motion."},
                    {"regional": "బలం (Balam)", "english": "Force", "definition": "An interaction that changes or tends to change the state of rest or motion."},
                    {"regional": "ద్రవ్యవేగం (Dravyavegam)", "english": "Momentum", "definition": "Quantity of motion measured by mass times velocity."},
                    {"regional": "త్వరణం (Tvaranam)", "english": "Acceleration", "definition": "The rate at which an object changes its velocity."},
                    {"regional": "ద్రవ్యరాశి (Dravyarasi)", "english": "Mass", "definition": "The amount of matter contained in a body."}
                ],
                "hi": [
                    {"regional": "जड़त्व (Jadatva)", "english": "Inertia", "definition": "The inherent property of a body to resist changes in motion."},
                    {"regional": "बल (Bal)", "english": "Force", "definition": "An external agency that changes or tends to change the state of motion."},
                    {"regional": "संवेग (Samveg)", "english": "Momentum", "definition": "The quantity of motion possessed by a body (p = mv)."},
                    {"regional": "त्वरण (Tvaran)", "english": "Acceleration", "definition": "The time rate of change of velocity."},
                    {"regional": "द्रव्यमान (Dravyamaan)", "english": "Mass", "definition": "The fundamental measure of inertia."}
                ]
            },
            "math": {
                "kn": [
                    {"regional": "ಅವಕಲನ (Avakalana)", "english": "Differentiation / Derivative", "definition": "Calculating instantaneous rate of change."},
                    {"regional": "ಸ್ಪರ್ಶಕ (Sparshaka)", "english": "Tangent", "definition": "A straight line touching a curve at a single point."},
                    {"regional": "ಮಿತಿ (Miti)", "english": "Limit", "definition": "The value that a function approaches as input approaches some value."}
                ],
                "te": [
                    {"regional": "అవకలనం (Avakalanam)", "english": "Differentiation", "definition": "Finding the instantaneous rate of change."},
                    {"regional": "స్పర్శరేఖ (Sparsharekha)", "english": "Tangent", "definition": "A line that touches a curve at only one point."}
                ],
                "hi": [
                    {"regional": "अवकलन (Avakalan)", "english": "Differentiation / Derivative", "definition": "The instantaneous rate of change of a function."},
                    {"regional": "स्पर्शरेखा (Sparshrekha)", "english": "Tangent", "definition": "A line touching a curve without intersecting at that point."}
                ]
            }
        }

        self.sentence_templates = [
            {
                "id": "template_1",
                "purpose": "Stating a scientific law formally",
                "pattern": "According to [Law Name], when an external force acts on [Subject], it produces an acceleration directly proportional to [Variable A] and inversely proportional to [Variable B].",
                "example": "According to Newton's Second Law, when an external unbalanced force acts on an object, it produces an acceleration directly proportional to the force and inversely proportional to its mass."
            },
            {
                "id": "template_2",
                "purpose": "Explaining cause and effect in exams",
                "pattern": "Since [Factor A] increases by [Amount], the resulting [Factor B] consequently [increases / decreases] due to [Physical Principle].",
                "example": "Since the time of contact increases when hands are drawn back, the resulting impulsive force consequently decreases due to the momentum-impulse theorem."
            },
            {
                "id": "template_3",
                "purpose": "Defining mathematical relationships",
                "pattern": "The derivative f'(x) represents the instantaneous rate of change of [Function] with respect to [Variable], defined as the limit of [Difference Quotient] as h approaches zero.",
                "example": "The derivative f'(x) represents the instantaneous rate of change of distance with respect to time, defined as the limit of delta s over delta t as delta t approaches zero."
            }
        ]

    def get_bridge_data(self, topic: str, regional_lang: str) -> Dict[str, Any]:
        """Provides bilingual glossary and academic sentence building blocks."""
        t_low = topic.lower()
        domain = "math" if any(w in t_low for w in ["math", "derivative", "calculus", "limit", "quadratic"]) else "physics"

        domain_terms = self.glossary.get(domain, self.glossary["physics"])
        terms = domain_terms.get(regional_lang, domain_terms.get("kn", []))

        return {
            "topic": topic,
            "regionalLanguage": regional_lang,
            "domain": domain,
            "bilingualGlossary": terms,
            "sentenceTemplates": self.sentence_templates,
            "bridgePrompt": f"You understood {topic} in your regional language. Now let's explore the academic English phrasing used in national examinations and higher studies!"
        }

language_bridge_service = LanguageBridgeService()
