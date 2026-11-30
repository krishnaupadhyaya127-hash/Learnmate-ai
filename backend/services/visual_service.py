from typing import Dict, Any, List, Optional

class VisualService:
    def __init__(self):
        self.catalog = self._build_visual_catalog()

    def _build_visual_catalog(self) -> Dict[str, Dict[str, Any]]:
        return {
            "newton_second_law": {
                "id": "newton_second_law",
                "title": "Newton's Second Law: Force, Mass & Acceleration (F = ma)",
                "subject": "Physics",
                "type": "physics_simulation",
                "description": "Interactive dynamics cart demonstrating how varying force and mass directly alters acceleration.",
                "defaultParams": {"force": 20, "mass": 5, "friction": 0.1},
                "paramControls": [
                    {"name": "force", "label": "Applied Force (N)", "min": 0, "max": 100, "step": 5, "unit": "N"},
                    {"name": "mass", "label": "Object Mass (kg)", "min": 1, "max": 20, "step": 1, "unit": "kg"}
                ],
                "explanationSteps": [
                    {"step": 1, "text": "Observe the object at rest. No net unbalanced force means acceleration = 0.", "highlight": "cart"},
                    {"step": 2, "text": "Apply a rightward force (F). The green arrow represents the force vector.", "highlight": "forceVector"},
                    {"step": 3, "text": "By F = m * a, acceleration a = F / m. Notice how a heavier mass accelerates slower for the same force.", "highlight": "accelerationGauge"},
                    {"step": 4, "text": "Velocity builds up over time: v = u + at.", "highlight": "velocityVector"}
                ],
                "formula": "F = m \\cdot a \\implies a = \\frac{F}{m}",
                "educationalVideos": [
                    {"title": "Khan Academy: Newton's Second Law of Motion", "source": "Khan Academy", "url": "https://www.khanacademy.org/science/physics/forces-newtons-laws"},
                    {"title": "3Blue1Brown: Essence of Calculus & Physics Dynamics", "source": "3Blue1Brown", "url": "https://www.youtube.com/watch?v=WUvTyaaNkzM"}
                ]
            },
            "newton_third_law": {
                "id": "newton_third_law",
                "title": "Newton's Third Law: Action & Reaction Pairs",
                "subject": "Physics",
                "type": "vector_interaction",
                "description": "Visualizing equal and opposite interaction forces acting on two distinct bodies.",
                "defaultParams": {"collisionStrength": 50},
                "paramControls": [
                    {"name": "collisionStrength", "label": "Impact Impulse (N)", "min": 10, "max": 100, "step": 10, "unit": "N"}
                ],
                "explanationSteps": [
                    {"step": 1, "text": "Object A and Object B interact upon contact.", "highlight": "contactSurface"},
                    {"step": 2, "text": "Object A exerts force F_AB onto Object B.", "highlight": "actionVector"},
                    {"step": 3, "text": "Object B simultaneously exerts force F_BA = -F_AB back onto Object A.", "highlight": "reactionVector"},
                    {"step": 4, "text": "Crucial concept: Forces act on DIFFERENT bodies, so they never cancel each other out!", "highlight": "distinctBodies"}
                ],
                "formula": "\\vec{F}_{AB} = -\\vec{F}_{BA}",
                "educationalVideos": [
                    {"title": "CrashCourse Physics: Newton's 3rd Law & Momentum", "source": "CrashCourse", "url": "https://www.youtube.com/watch?v=TVAxASr0iUY"}
                ]
            },
            "calculus_derivative": {
                "id": "calculus_derivative",
                "title": "Geometric Meaning of Derivative: Tangent Slope",
                "subject": "Mathematics",
                "type": "math_graph",
                "description": "Interactive graph of y = x^2 showing the secant line collapsing into the instantaneous tangent line as delta x approaches 0.",
                "defaultParams": {"xVal": 2.0, "deltaX": 1.0},
                "paramControls": [
                    {"name": "xVal", "label": "Point x", "min": -3.0, "max": 3.0, "step": 0.2, "unit": ""},
                    {"name": "deltaX", "label": "Secant Δx (Approach 0)", "min": 0.05, "max": 2.0, "step": 0.05, "unit": ""}
                ],
                "explanationSteps": [
                    {"step": 1, "text": "Consider the continuous function f(x) = x^2.", "highlight": "curve"},
                    {"step": 2, "text": "Pick point P(x, f(x)) and nearby point Q(x + Δx, f(x + Δx)).", "highlight": "pointsPQ"},
                    {"step": 3, "text": "The secant line slope is [f(x + Δx) - f(x)] / Δx.", "highlight": "secantLine"},
                    {"step": 4, "text": "Drag Δx towards 0. Notice the secant becomes the tangent line! The slope is 2x.", "highlight": "tangentLine"}
                ],
                "formula": "f'(x) = \\lim_{\\Delta x \\to 0} \\frac{f(x + \\Delta x) - f(x)}{\\Delta x}",
                "educationalVideos": [
                    {"title": "3Blue1Brown: The Paradox of the Derivative", "source": "3Blue1Brown", "url": "https://www.youtube.com/watch?v=9vKqVkMQHKk"},
                    {"title": "Khan Academy: Derivative as instantaneous rate of change", "source": "Khan Academy", "url": "https://www.khanacademy.org/math/calculus-1"}
                ]
            },
            "quadratic_function": {
                "id": "quadratic_function",
                "title": "Quadratic Parabola: f(x) = ax² + bx + c",
                "subject": "Mathematics",
                "type": "math_graph",
                "description": "Adjust polynomial coefficients to see vertex, roots, axis of symmetry and concavity shift in real-time.",
                "defaultParams": {"a": 1, "b": -2, "c": -3},
                "paramControls": [
                    {"name": "a", "label": "Coefficient a (Curvature)", "min": -3, "max": 3, "step": 0.5, "unit": ""},
                    {"name": "b", "label": "Coefficient b (Tilt)", "min": -5, "max": 5, "step": 1, "unit": ""},
                    {"name": "c", "label": "Constant c (y-intercept)", "min": -5, "max": 5, "step": 1, "unit": ""}
                ],
                "explanationSteps": [
                    {"step": 1, "text": "Sign of 'a' controls whether the parabola opens upwards (a > 0) or downwards (a < 0).", "highlight": "concavity"},
                    {"step": 2, "text": "The vertex occurs at x = -b / (2a).", "highlight": "vertexPoint"},
                    {"step": 3, "text": "The discriminant D = b^2 - 4ac determines whether there are 2 real roots, 1 root, or complex roots.", "highlight": "roots"}
                ],
                "formula": "x = \\frac{-b \\pm \\sqrt{b^2 - 4ac}}{2a}",
                "educationalVideos": [
                    {"title": "Khan Academy: Graphing Quadratics", "source": "Khan Academy", "url": "https://www.khanacademy.org/math/algebra/x2f8bb11595b61c86:quadratic-functions-equations"}
                ]
            },
            "sorting_algorithms": {
                "id": "sorting_algorithms",
                "title": "Interactive Sorting Visualizer (Bubble vs Merge Sort)",
                "subject": "Computer Science",
                "type": "algorithm_visualizer",
                "description": "Step-by-step array comparison, swaps, and divide-and-conquer recursion tree.",
                "defaultParams": {"arraySize": 8, "speed": 1},
                "paramControls": [
                    {"name": "arraySize", "label": "Number of Elements", "min": 5, "max": 12, "step": 1, "unit": ""},
                    {"name": "speed", "label": "Animation Speed", "min": 0.5, "max": 2.0, "step": 0.5, "unit": "x"}
                ],
                "explanationSteps": [
                    {"step": 1, "text": "Unsorted array represented by bar heights.", "highlight": "arrayBars"},
                    {"step": 2, "text": "Compare adjacent elements A[i] and A[i+1].", "highlight": "comparingBars"},
                    {"step": 3, "text": "If out of order, swap positions. Notice the largest element bubbles to the right.", "highlight": "swappedBars"},
                    {"step": 4, "text": "Merge sort divides array into subarrays before merging in O(n log n) time.", "highlight": "mergeTree"}
                ],
                "formula": "T_{Bubble}(n) = O(n^2), \\quad T_{Merge}(n) = O(n \\log n)",
                "educationalVideos": [
                    {"title": "VisuAlgo: Visualizing Sorting Algorithms", "source": "VisuAlgo", "url": "https://visualgo.net/en/sorting"},
                    {"title": "MIT OpenCourseWare: Introduction to Algorithms", "source": "MIT OCW", "url": "https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020"}
                ]
            },
            "chemical_bonding": {
                "id": "chemical_bonding",
                "title": "Chemical Bonding: Covalent & Ionic Electron Sharing",
                "subject": "Chemistry",
                "type": "chemistry_model",
                "description": "Valence shell electrons, octet rule, and bonding between atoms (Water H2O and Salt NaCl).",
                "defaultParams": {"molecule": "H2O"},
                "paramControls": [
                    {"name": "molecule", "label": "Molecule / Bond Type", "options": ["H2O (Polar Covalent)", "NaCl (Ionic Transfer)", "CO2 (Double Covalent)"]}
                ],
                "explanationSteps": [
                    {"step": 1, "text": "Atoms interact to complete stable valence octets.", "highlight": "valenceShell"},
                    {"step": 2, "text": "In covalent bonding (e.g. H2O), electron pairs are shared between atoms.", "highlight": "sharedPair"},
                    {"step": 3, "text": "Oxygen has higher electronegativity, creating a dipole moment.", "highlight": "dipoleCharges"}
                ],
                "formula": "2H_2 + O_2 \\longrightarrow 2H_2O + \\text{Energy}",
                "educationalVideos": [
                    {"title": "CrashCourse Chemistry: Types of Chemical Bonds", "source": "CrashCourse", "url": "https://www.youtube.com/watch?v=QXT4OVM4vXI"}
                ]
            },
            "circuit_simulation": {
                "id": "circuit_simulation",
                "title": "Ohm's Law & Circuit Analysis: Voltage, Current & Resistance",
                "subject": "Physics / Electronics",
                "type": "circuit_simulation",
                "description": "Interactive closed DC circuit demonstrating Ohm's Law (V = I * R). Adjust voltage and resistance to observe live current and electron flow.",
                "defaultParams": {"voltage": 12, "resistance": 4},
                "paramControls": [
                    {"name": "voltage", "label": "Applied Voltage (V)", "min": 1, "max": 24, "step": 1, "unit": "V"},
                    {"name": "resistance", "label": "Resistance (R)", "min": 1, "max": 20, "step": 1, "unit": "Ω"}
                ],
                "explanationSteps": [
                    {"step": 1, "text": "The battery provides a potential difference (V), creating an electric field across the circuit.", "highlight": "battery"},
                    {"step": 2, "text": "Electrons flow through the conductive wire towards the positive terminal. Conventional current flows opposite.", "highlight": "wire"},
                    {"step": 3, "text": "The resistor (R) impedes charge flow, converting electrical energy into heat.", "highlight": "resistor"},
                    {"step": 4, "text": "Current I = V / R. Notice how increasing resistance decreases current flow in real time.", "highlight": "currentMeter"}
                ],
                "formula": "V = I \\cdot R \\implies I = \\frac{V}{R}, \\quad P = V \\cdot I",
                "educationalVideos": [
                    {"title": "Khan Academy: Ohm's Law and Circuit Analysis", "source": "Khan Academy", "url": "https://www.khanacademy.org/science/physics/circuits-topic"},
                    {"title": "The Organic Chemistry Tutor: Ohm's Law Practice Problems", "source": "Organic Chemistry Tutor", "url": "https://www.youtube.com/watch?v=HsLLq6Rm54U"}
                ]
            },
            "photosynthesis_biology": {
                "id": "photosynthesis_biology",
                "title": "Photosynthesis & Cellular Energy Flow in Plants",
                "subject": "Biology",
                "type": "biology_model",
                "description": "Interactive cellular plant model showing chloroplast light absorption, water splitting, and glucose synthesis.",
                "defaultParams": {"lightIntensity": 70, "co2Concentration": 50},
                "paramControls": [
                    {"name": "lightIntensity", "label": "Sunlight Intensity", "min": 10, "max": 100, "step": 10, "unit": "%"},
                    {"name": "co2Concentration", "label": "CO2 Concentration", "min": 10, "max": 100, "step": 10, "unit": "ppm"}
                ],
                "explanationSteps": [
                    {"step": 1, "text": "Sunlight photons strike chlorophyll pigments inside the thylakoid membrane.", "highlight": "thylakoid"},
                    {"step": 2, "text": "Photolysis splits H2O molecules into protons, electrons, and releasing O2 gas.", "highlight": "waterSplitting"},
                    {"step": 3, "text": "ATP and NADPH from light reactions power the Calvin Cycle in the stroma.", "highlight": "stroma"},
                    {"step": 4, "text": "Carbon fixation converts CO2 into high-energy glucose (C6H12O6).", "highlight": "glucoseProduct"}
                ],
                "formula": "6\\text{CO}_2 + 6\\text{H}_2\\text{O} + h\\nu \\xrightarrow{\\text{Chlorophyll}} \\text{C}_6\\text{H}_{12}\\text{O}_6 + 6\\text{O}_2",
                "educationalVideos": [
                    {"title": "CrashCourse Biology: Photosynthesis", "source": "CrashCourse", "url": "https://www.youtube.com/watch?v=sQK3Yr4Sc_k"},
                    {"title": "Amoeba Sisters: Photosynthesis and the Teeny Tiny Pigment Pancakes", "source": "Amoeba Sisters", "url": "https://www.youtube.com/watch?v=uixA8ZXx0KU"}
                ]
            },
            "wave_optics": {
                "id": "wave_optics",
                "title": "Wave Motion & Optics: Frequency, Wavelength & Velocity",
                "subject": "Physics",
                "type": "wave_simulation",
                "description": "Transverse wave oscillation demonstrating relationship between frequency (f), wavelength (λ), and wave speed (v = fλ).",
                "defaultParams": {"frequency": 2, "amplitude": 30},
                "paramControls": [
                    {"name": "frequency", "label": "Wave Frequency (f)", "min": 1, "max": 5, "step": 0.5, "unit": "Hz"},
                    {"name": "amplitude", "label": "Wave Amplitude (A)", "min": 10, "max": 60, "step": 5, "unit": "px"}
                ],
                "explanationSteps": [
                    {"step": 1, "text": "Particles oscillate perpendicular to the direction of wave propagation.", "highlight": "oscillation"},
                    {"step": 2, "text": "The distance between consecutive crests is the wavelength (λ).", "highlight": "crest"},
                    {"step": 3, "text": "Wave speed v = f * λ remains constant in a uniform medium.", "highlight": "speed"}
                ],
                "formula": "v = f \\cdot \\lambda, \\quad y(x,t) = A \\sin(kx - \\omega t)",
                "educationalVideos": [
                    {"title": "Khan Academy: Wave Characteristics", "source": "Khan Academy", "url": "https://www.khanacademy.org/science/physics/mechanical-waves-and-sound"}
                ]
            },
            "automata_dfa_minimization": {
                "id": "automata_dfa_minimization",
                "title": "DFA Minimization: Table-Filling & State Equivalence Graph",
                "subject": "Computer Science / Theory of Computation",
                "type": "automata_graph",
                "description": "Interactive finite state machine demonstrating DFA minimization via Table-Filling (Myhill-Nerode) algorithm. Visualizes 8 initial states collapsing into 5 minimal equivalence classes [A,G], [B,F], [C,E], [D], and [H].",
                "defaultParams": {"inputSymbol": 0, "stepStage": 1},
                "paramControls": [
                    {"name": "inputSymbol", "label": "Test Input Symbol (0 or 1)", "min": 0, "max": 1, "step": 1, "unit": ""},
                    {"name": "stepStage", "label": "Minimization Stage (1 to 4)", "min": 1, "max": 4, "step": 1, "unit": ""}
                ],
                "explanationSteps": [
                    {"step": 1, "text": "Initial DFA has 8 states {A, B, C, D, E, F, G, H} with H as accepting state.", "highlight": "initialStates"},
                    {"step": 2, "text": "Table-Filling marks pairs with one final state (H) and one non-final state as distinguishable (X).", "highlight": "tableFilling"},
                    {"step": 3, "text": "Indistinguishable state pairs (A,G), (B,F), and (C,E) have identical transitions on 0 and 1.", "highlight": "mergedClasses"},
                    {"step": 4, "text": "Minimal DFA constructed with 5 states: [A,G], [B,F], [C,E], [D], [H], preserving exact language recognition.", "highlight": "minimalDFA"}
                ],
                "formula": "p \\approx q \\iff \\forall w \\in \\Sigma^*, \\hat{\\delta}(p, w) \\in F \\iff \\hat{\\delta}(q, w) \\in F",
                "educationalVideos": [
                    {"title": "Gate Smashers: DFA Minimization Table Filling Method", "source": "Gate Smashers", "url": "https://www.youtube.com/watch?v=kYvH5m7qfA4"},
                    {"title": "NPTEL: Minimization of Automata and Myhill-Nerode Theorem", "source": "NPTEL", "url": "https://nptel.ac.in/courses/106104028"}
                ]
            },
            "sepm_engineering_research": {
                "id": "sepm_engineering_research",
                "title": "Types of Engineering Research: Methodology & Classification (SEPM)",
                "subject": "Software Engineering & SEPM",
                "type": "research_methodology_flow",
                "description": "Interactive engineering research methodology showing Descriptive vs Analytical, Applied vs Fundamental, and Quantitative vs Qualitative research models.",
                "defaultParams": {"empiricalRigour": 80, "activePillar": 1},
                "paramControls": [
                    {"name": "activePillar", "label": "Research Dimension (1: Desc/Anal, 2: App/Fund, 3: Quant/Qual)", "min": 1, "max": 3, "step": 1, "unit": ""},
                    {"name": "empiricalRigour", "label": "Analytical Rigour Level", "min": 20, "max": 100, "step": 10, "unit": "%"}
                ],
                "explanationSteps": [
                    {"step": 1, "text": "Descriptive Research observes and presents existing facts without changing conditions; Analytical Research uses existing data to critically evaluate hypotheses.", "highlight": "descAnal"},
                    {"step": 2, "text": "Applied Research solves immediate real-world industrial problems; Fundamental Research develops new theories and long-term scientific knowledge.", "highlight": "appFund"},
                    {"step": 3, "text": "Quantitative Research analyzes numerical metrics and statistics; Qualitative Research studies human, behavioral, and architectural qualities.", "highlight": "quantQual"},
                    {"step": 4, "text": "Holistic engineering projects synthesize all three dimensions to produce verified, high-impact industrial solutions.", "highlight": "synthesis"}
                ],
                "formula": "\\text{Engineering Methodology} = \\text{Descriptive/Analytical} + \\text{Applied/Basic} + \\text{Quant/Qual}",
                "educationalVideos": [
                    {"title": "NPTEL: Research Methodology in Engineering", "source": "NPTEL", "url": "https://nptel.ac.in/courses/121106007"}
                ]
            }
        }

    def generate_dynamic_visual(self, topic: str, content: str = "", subject: str = "") -> Dict[str, Any]:
        """Generates a dynamic visual specification tailored to the user's specific uploaded topic and notes."""
        clean_topic = topic.strip()
        sub = subject.strip() if subject and subject != "Uploaded Material" else "Study Material"

        # Extract meaningful keywords from content
        words = [w for w in content.split() if len(w) > 4 and w.isalpha()]
        key_term_1 = words[0].title() if len(words) > 0 else "Input State"
        key_term_2 = words[3].title() if len(words) > 3 else "Transformation"
        key_term_3 = words[6].title() if len(words) > 6 else "Output Principle"

        return {
            "id": "dynamic_concept_flow",
            "title": f"Interactive Concept Model: {clean_topic}",
            "subject": sub,
            "type": "dynamic_concept_model",
            "description": f"Real-time conceptual architecture and process simulation representing {clean_topic} from your uploaded study notes.",
            "defaultParams": {"intensity": 60, "flowSpeed": 1.5},
            "paramControls": [
                {"name": "intensity", "label": "Concept Intensity", "min": 10, "max": 100, "step": 10, "unit": "%"},
                {"name": "flowSpeed", "label": "Dynamic Flow Speed", "min": 0.5, "max": 3.0, "step": 0.5, "unit": "x"}
            ],
            "explanationSteps": [
                {"step": 1, "text": f"Stage 1 ({key_term_1}): Core foundational condition and initial parameters of {clean_topic}.", "highlight": "inputNode"},
                {"step": 2, "text": f"Stage 2 ({key_term_2}): Mechanism, active interaction, and governing rules from your notes.", "highlight": "processNode"},
                {"step": 3, "text": f"Stage 3 ({key_term_3}): Equilibrium, resultant output, and practical implications.", "highlight": "outputNode"}
            ],
            "formula": f"\\text{{{clean_topic}}} \\implies \\text{{{key_term_1}}} \\xrightarrow{{\\Delta}} \\text{{{key_term_3}}}",
            "educationalVideos": [
                {"title": f"Educational Resource: {clean_topic}", "source": "Open Courseware", "url": "https://www.khanacademy.org"}
            ]
        }

    def detect_visual_concept(self, topic: str, content: str = "", subject: str = "") -> Dict[str, Any]:
        """Maps topic keywords to the most accurate educational visualization."""
        t_topic = topic.lower()
        t_all = (topic + " " + content[:400]).lower()

        # 1. SEPM / Engineering Research & Methodology
        if any(k in t_topic for k in ["sepm", "engineering research", "descriptive research", "analytical research", "applied research", "fundamental research", "quantitative research", "types of engineering", "project management"]):
            return self.catalog["sepm_engineering_research"]

        # 2. DFA Minimization / Automata / Theory of Computation
        if any(k in t_topic for k in ["dfa", "automata", "myhill", "nerode", "table-filling", "table filling"]):
            return self.catalog["automata_dfa_minimization"]

        # 3. Circuit / Electricity / Ohm's Law
        if any(k in t_topic for k in ["ohm", "circuit", "resistor", "voltage", "kirchhoff", "v = ir", "potentiometer"]):
            return self.catalog["circuit_simulation"]

        # 4. Photosynthesis / Plant Biology / Chloroplast
        if any(k in t_topic for k in ["photo", "chloroplast", "chlorophyll", "calvin cycle", "thylakoid"]):
            return self.catalog["photosynthesis_biology"]

        # 5. Wave Motion & Optics
        if any(k in t_topic for k in ["wave", "optic", "refract", "wavelength", "frequency", "diffraction"]):
            return self.catalog["wave_optics"]

        # 6. Newton's Laws & Dynamics
        if any(k in t_topic for k in ["newton", "acceleration", "f = ma", "momentum"]):
            if "third" in t_topic or "action" in t_topic or "reaction" in t_topic:
                return self.catalog["newton_third_law"]
            return self.catalog["newton_second_law"]

        # 7. Calculus / Derivatives
        if any(k in t_topic for k in ["derivative", "calculus", "differentiation"]):
            return self.catalog["calculus_derivative"]

        # 8. Quadratic / Parabola
        if any(k in t_topic for k in ["quadratic", "parabola"]):
            return self.catalog["quadratic_function"]

        # 9. Sorting / Algorithms
        if any(k in t_topic for k in ["bubble sort", "merge sort", "quick sort", "sorting algorithm"]):
            return self.catalog["sorting_algorithms"]

        # 10. Chemistry / Bonding
        if any(k in t_topic for k in ["chemical bond", "covalent", "ionic bond", "molecule"]):
            return self.catalog["chemical_bonding"]

        # Secondary check in top 400 chars of content if topic was generic
        if any(k in t_all for k in ["sepm", "engineering research", "descriptive research"]):
            return self.catalog["sepm_engineering_research"]
        if any(k in t_all for k in ["dfa", "automata", "myhill", "nerode"]):
            return self.catalog["automata_dfa_minimization"]

        # DYNAMIC VISUAL FOR ANY OTHER TOPIC (SEPM, Architecture, Database, Operating Systems, etc.)!
        return self.generate_dynamic_visual(topic=topic, content=content, subject=subject)

    def get_visual_by_id(self, visual_id: str) -> Optional[Dict[str, Any]]:
        return self.catalog.get(visual_id)

    def list_all_visuals(self) -> List[Dict[str, Any]]:
        return list(self.catalog.values())

visual_service = VisualService()
