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
                "availableViews": ["animation", "chart"],
                "isIllustrative": True,
                "chartSpec": {
                    "kind": "newton_accel",
                    "title": "Acceleration vs Applied Force (a = F / m)",
                    "xLabel": "Force F (N)",
                    "yLabel": "Acceleration a (m/s²)"
                },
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
                "availableViews": ["chart", "animation"],
                "isIllustrative": True,
                "chartSpec": {
                    "kind": "derivative_tangent",
                    "title": "f(x) = x² with Secant & Tangent Line",
                    "xLabel": "x",
                    "yLabel": "f(x) = x²"
                },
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
                "availableViews": ["chart", "animation"],
                "isIllustrative": True,
                "chartSpec": {
                    "kind": "quadratic",
                    "title": "Quadratic Curve f(x) = ax² + bx + c",
                    "xLabel": "x",
                    "yLabel": "f(x)"
                },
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
                "title": "Bubble Sort — Step-by-Step Algorithm Execution",
                "subject": "Computer Science",
                "type": "algorithm_visualizer",
                "availableViews": ["algorithm", "chart"],
                "isIllustrative": True,
                "algorithmMeta": {
                    "algorithmKey": "bubble_sort",
                    "name": "Bubble Sort",
                    "category": "Sorting",
                    "defaultInput": [64, 34, 25, 12, 22, 11, 90],
                    "complexity": {
                        "best": "O(n)",
                        "average": "O(n²)",
                        "worst": "O(n²)",
                        "space": "O(1)"
                    },
                    "pseudocode": [
                        "for i = 0 to n - 2:",
                        "  swapped = false",
                        "  for j = 0 to n - i - 2:",
                        "    if A[j] > A[j + 1]:",
                        "      swap(A[j], A[j + 1]); swapped = true",
                        "  if not swapped: break"
                    ]
                },
                "chartSpec": {
                    "kind": "complexity_comparison",
                    "title": "Sorting Time Complexity Growth",
                    "xLabel": "Input Size (n)",
                    "yLabel": "Operations"
                },
                "description": "Step-by-step array comparison, swaps, pseudocode trace, and asymptotic complexity.",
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
                "availableViews": ["animation", "chart"],
                "isIllustrative": True,
                "chartSpec": {
                    "kind": "ohms_law_vi",
                    "title": "Ohm's Law Characteristic Curve (I = V / R)",
                    "xLabel": "Voltage V (Volts)",
                    "yLabel": "Current I (Amperes)"
                },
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
                "availableViews": ["animation", "chart"],
                "isIllustrative": True,
                "chartSpec": {
                    "kind": "photosynthesis_rate",
                    "title": "Photosynthetic Rate vs Light Intensity (Illustrative Model)",
                    "xLabel": "Light Intensity (%)",
                    "yLabel": "Relative O₂ Evolution (%)"
                },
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
                "availableViews": ["animation", "chart"],
                "isIllustrative": True,
                "chartSpec": {
                    "kind": "sine_wave",
                    "title": "Transverse Wave y(x) = A sin(kx)",
                    "xLabel": "Position x",
                    "yLabel": "Displacement y"
                },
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
            },
            "projectile_motion": {
                "id": "projectile_motion",
                "title": "Projectile Motion: Parabolic Trajectory, Range & Max Height",
                "subject": "Physics",
                "type": "projectile_simulation",
                "availableViews": ["animation", "chart"],
                "isIllustrative": True,
                "chartSpec": {
                    "kind": "projectile_trajectory",
                    "title": "Parabolic Trajectory y(x) = x tanθ - gx² / (2u² cos²θ)",
                    "xLabel": "Horizontal Distance x (m)",
                    "yLabel": "Vertical Height y (m)"
                },
                "description": "Interactive 2D kinematics simulation showing horizontal (ux) and vertical (uy) velocity components under gravity.",
                "defaultParams": {"velocity": 28, "angle": 45, "gravity": 9.8},
                "paramControls": [
                    {"name": "velocity", "label": "Launch Speed u", "min": 10, "max": 50, "step": 2, "unit": "m/s"},
                    {"name": "angle", "label": "Launch Angle θ", "min": 15, "max": 75, "step": 5, "unit": "°"},
                    {"name": "gravity", "label": "Gravity g", "min": 1.6, "max": 15.0, "step": 0.2, "unit": "m/s²"}
                ],
                "explanationSteps": [
                    {"step": 1, "text": "Launch velocity u splits into horizontal ux = u cosθ (constant) and vertical uy = u sinθ.", "highlight": "launchVector"},
                    {"step": 2, "text": "As the projectile rises, gravity decelerates vy until vy = 0 at Maximum Height H.", "highlight": "maxHeight"},
                    {"step": 3, "text": "Horizontal velocity ux stays constant because no horizontal force acts (ignoring air drag).", "highlight": "trajectoryArc"},
                    {"step": 4, "text": "The projectile lands at Range R = (u² sin 2θ) / g, maximized at θ = 45°.", "highlight": "rangeMarker"}
                ],
                "formula": "R = \\frac{u^2 \\sin(2\\theta)}{g}, \\quad H = \\frac{u^2 \\sin^2(\\theta)}{2g}, \\quad T = \\frac{2u \\sin(\\theta)}{g}",
                "educationalVideos": [
                    {"title": "Khan Academy: Projectile Motion & Kinematics", "source": "Khan Academy", "url": "https://www.khanacademy.org/science/physics/two-dimensional-motion"}
                ]
            },
            "blood_circulation": {
                "id": "blood_circulation",
                "title": "Human Blood Circulation: Pulmonary & Systemic Double Loop",
                "subject": "Biology",
                "type": "blood_circulation",
                "availableViews": ["animation", "diagram"],
                "isIllustrative": True,
                "description": "Labelled 4-chamber heart diagram with animated oxygenated (red) and deoxygenated (blue) blood flow across lungs and body tissues.",
                "defaultParams": {"heartRate": 72},
                "paramControls": [
                    {"name": "heartRate", "label": "Heart Rate (BPM)", "min": 50, "max": 140, "step": 5, "unit": "bpm"}
                ],
                "explanationSteps": [
                    {"step": 1, "text": "Deoxygenated blood from body tissues enters the Right Atrium via Vena Cava and moves to the Right Ventricle.", "highlight": "rightHeart"},
                    {"step": 2, "text": "Right Ventricle pumps deoxygenated blood via Pulmonary Artery to the Lungs for gas exchange (CO₂ out, O₂ in).", "highlight": "lungs"},
                    {"step": 3, "text": "Oxygen-rich blood returns via Pulmonary Vein into the Left Atrium and enters the Left Ventricle.", "highlight": "leftHeart"},
                    {"step": 4, "text": "Left Ventricle pumps oxygenated blood through the Aorta to all body organs (Systemic Circulation).", "highlight": "systemicBody"}
                ],
                "formula": "\\text{Double Circulation} = \\text{Pulmonary Loop (Heart} \\leftrightarrow \\text{Lungs)} + \\text{Systemic Loop (Heart} \\leftrightarrow \\text{Body)}",
                "educationalVideos": [
                    {"title": "Khan Academy: Circulatory System & The Heart", "source": "Khan Academy", "url": "https://www.khanacademy.org/science/high-school-biology/hs-human-body-systems/hs-the-circulatory-and-respiratory-systems"}
                ]
            }
        }

    def _extract_source_terms(self, content: str, topic: str) -> Dict[str, Any]:
        """Extracts real headings, steps, comparisons, and key concepts from uploaded content."""
        import re
        lines = [ln.strip() for ln in (content or "").split("\n") if len(ln.strip()) > 6]
        clean_lines = [re.sub(r'^(#+\s*|\-\s*|\*\s*|\d+[\.\)]\s*)', '', ln).replace("**", "").strip() for ln in lines]

        # Extract short labels (3-6 words) from lines
        nodes: List[str] = []
        for cl in clean_lines:
            words = cl.split()
            if 2 <= len(words) <= 8:
                nodes.append(cl[:42])
            elif len(words) > 8:
                nodes.append(" ".join(words[:5]) + "...")
            if len(nodes) >= 6:
                break

        if not nodes:
            nodes = [topic[:36], "Core Mechanism", "Key Relationship", "Practical Outcome"]

        # Detect comparisons (A vs B or colon pairs)
        comparisons: List[Dict[str, str]] = []
        for cl in clean_lines:
            m_vs = re.search(r'([A-Za-z0-9\s]{3,28})\s+(?:vs\.?|versus)\s+([A-Za-z0-9\s]{3,28})', cl, re.IGNORECASE)
            if m_vs:
                comparisons.append({"left": m_vs.group(1).strip(), "right": m_vs.group(2).strip(), "detail": cl[:80]})
            elif ":" in cl and len(cl.split(":", 1)[0]) < 32:
                k, v = cl.split(":", 1)
                comparisons.append({"left": k.strip(), "right": v.strip()[:55], "detail": cl[:80]})
            if len(comparisons) >= 4:
                break

        # Detect numeric data pairs (e.g. "Step 1: 40", "2020 - 85%", "Trial 1 = 12.5") for real source charts
        data_points: List[Dict[str, Any]] = []
        for cl in clean_lines:
            m_num = re.match(r'^([A-Za-z0-9\s/\-\(\)]{2,24})[:=\-]\s*(-?\d+(?:\.\d+)?)', cl)
            if m_num:
                lbl = m_num.group(1).strip()
                try:
                    val = float(m_num.group(2))
                    data_points.append({"label": lbl[:18], "value": val})
                except ValueError:
                    pass
            if len(data_points) >= 8:
                break

        return {"nodes": nodes, "comparisons": comparisons, "clean_lines": clean_lines, "data_points": data_points}

    def build_algorithm_visual(self, algo_key: str) -> Dict[str, Any]:
        """Returns a complete algorithm visualizer spec with pseudocode, complexity, and default inputs."""
        specs: Dict[str, Dict[str, Any]] = {
            "bubble_sort": {
                "name": "Bubble Sort",
                "category": "Sorting",
                "defaultInput": [64, 34, 25, 12, 22, 11, 90],
                "complexity": {"best": "O(n)", "average": "O(n²)", "worst": "O(n²)", "space": "O(1)"},
                "formula": "T(n) = \\frac{n(n-1)}{2} = O(n^2)",
                "pseudocode": [
                    "for i = 0 to n - 2:",
                    "  swapped = false",
                    "  for j = 0 to n - i - 2:",
                    "    if A[j] > A[j + 1]:",
                    "      swap(A[j], A[j + 1]); swapped = true",
                    "  if not swapped: break"
                ],
                "steps": [
                    {"step": 1, "text": "Start from index 0 and compare adjacent pairs A[j] and A[j+1].", "highlight": "compare"},
                    {"step": 2, "text": "Swap whenever A[j] > A[j+1] so larger values bubble rightward.", "highlight": "swap"},
                    {"step": 3, "text": "After each pass, the rightmost unsorted element is in its final sorted position.", "highlight": "sorted"},
                    {"step": 4, "text": "Early exit if a full pass completes with zero swaps (Best Case O(n)).", "highlight": "complete"}
                ]
            },
            "selection_sort": {
                "name": "Selection Sort",
                "category": "Sorting",
                "defaultInput": [29, 10, 14, 37, 13, 25],
                "complexity": {"best": "O(n²)", "average": "O(n²)", "worst": "O(n²)", "space": "O(1)"},
                "formula": "T(n) = \\sum_{i=0}^{n-2} (n - 1 - i) = O(n^2)",
                "pseudocode": [
                    "for i = 0 to n - 2:",
                    "  minIdx = i",
                    "  for j = i + 1 to n - 1:",
                    "    if A[j] < A[minIdx]: minIdx = j",
                    "  swap(A[i], A[minIdx])"
                ],
                "steps": [
                    {"step": 1, "text": "Assume the first unsorted index i holds the minimum value.", "highlight": "minIdx"},
                    {"step": 2, "text": "Scan the remaining unsorted subarray to find the true minimum element.", "highlight": "scan"},
                    {"step": 3, "text": "Swap the minimum element into position i, expanding the sorted prefix.", "highlight": "swap"}
                ]
            },
            "insertion_sort": {
                "name": "Insertion Sort",
                "category": "Sorting",
                "defaultInput": [12, 11, 13, 5, 6, 18],
                "complexity": {"best": "O(n)", "average": "O(n²)", "worst": "O(n²)", "space": "O(1)"},
                "formula": "T_{best}(n) = O(n), \\quad T_{worst}(n) = O(n^2)",
                "pseudocode": [
                    "for i = 1 to n - 1:",
                    "  key = A[i]; j = i - 1",
                    "  while j >= 0 and A[j] > key:",
                    "    A[j + 1] = A[j]; j = j - 1",
                    "  A[j + 1] = key"
                ],
                "steps": [
                    {"step": 1, "text": "Pick key = A[i] from the unsorted portion.", "highlight": "key"},
                    {"step": 2, "text": "Shift larger elements in the sorted prefix one slot to the right.", "highlight": "shift"},
                    {"step": 3, "text": "Insert key into its correct sorted position.", "highlight": "insert"}
                ]
            },
            "merge_sort": {
                "name": "Merge Sort",
                "category": "Sorting",
                "defaultInput": [38, 27, 43, 3, 9, 82, 10],
                "complexity": {"best": "O(n log n)", "average": "O(n log n)", "worst": "O(n log n)", "space": "O(n)"},
                "formula": "T(n) = 2T(n/2) + O(n) = O(n \\log n)",
                "pseudocode": [
                    "mergeSort(A, l, r):",
                    "  if l >= r: return",
                    "  mid = (l + r) // 2",
                    "  mergeSort(A, l, mid)",
                    "  mergeSort(A, mid + 1, r)",
                    "  merge(A, l, mid, r)"
                ],
                "steps": [
                    {"step": 1, "text": "Divide the array recursively into halves until subarrays have size 1.", "highlight": "divide"},
                    {"step": 2, "text": "Compare front elements of left and right sorted subarrays.", "highlight": "compare"},
                    {"step": 3, "text": "Merge subarrays in sorted order back into the parent array.", "highlight": "merge"}
                ]
            },
            "quick_sort": {
                "name": "Quick Sort",
                "category": "Sorting",
                "defaultInput": [10, 7, 8, 9, 1, 5, 14],
                "complexity": {"best": "O(n log n)", "average": "O(n log n)", "worst": "O(n²)", "space": "O(log n)"},
                "formula": "T_{avg}(n) = 2T(n/2) + O(n) = O(n \\log n)",
                "pseudocode": [
                    "quickSort(A, low, high):",
                    "  if low < high:",
                    "    p = partition(A, low, high)",
                    "    quickSort(A, low, p - 1)",
                    "    quickSort(A, p + 1, high)"
                ],
                "steps": [
                    {"step": 1, "text": "Choose a pivot element (rightmost element A[high]).", "highlight": "pivot"},
                    {"step": 2, "text": "Partition elements so values <= pivot move left and > pivot move right.", "highlight": "partition"},
                    {"step": 3, "text": "Place pivot in its final sorted index and recurse on left/right partitions.", "highlight": "recurse"}
                ]
            },
            "binary_search": {
                "name": "Binary Search",
                "category": "Searching",
                "defaultInput": [3, 8, 14, 21, 29, 36, 44, 57, 68],
                "defaultTarget": 36,
                "complexity": {"best": "O(1)", "average": "O(log n)", "worst": "O(log n)", "space": "O(1)"},
                "formula": "T(n) = T(n/2) + O(1) = O(\\log_2 n)",
                "pseudocode": [
                    "low = 0, high = n - 1",
                    "while low <= high:",
                    "  mid = (low + high) // 2",
                    "  if A[mid] == target: return mid",
                    "  elif A[mid] < target: low = mid + 1",
                    "  else: high = mid - 1"
                ],
                "steps": [
                    {"step": 1, "text": "Initialize search bounds low = 0 and high = n - 1 on a sorted array.", "highlight": "bounds"},
                    {"step": 2, "text": "Compute midpoint mid = (low + high) // 2 and inspect A[mid].", "highlight": "mid"},
                    {"step": 3, "text": "Discard half the search space based on whether target is smaller or larger.", "highlight": "discard"},
                    {"step": 4, "text": "Repeat until A[mid] == target or low > high (not found).", "highlight": "found"}
                ]
            },
            "linear_search": {
                "name": "Linear Search",
                "category": "Searching",
                "defaultInput": [18, 42, 7, 29, 15, 36, 11],
                "defaultTarget": 29,
                "complexity": {"best": "O(1)", "average": "O(n)", "worst": "O(n)", "space": "O(1)"},
                "formula": "T(n) = O(n)",
                "pseudocode": [
                    "for i = 0 to n - 1:",
                    "  if A[i] == target:",
                    "    return i",
                    "return -1"
                ],
                "steps": [
                    {"step": 1, "text": "Start at index 0 and check A[i] sequentially.", "highlight": "scan"},
                    {"step": 2, "text": "If A[i] equals target, return index i immediately.", "highlight": "found"}
                ]
            },
            "bfs": {
                "name": "Breadth-First Search (BFS)",
                "category": "Graph Traversal",
                "defaultInput": [0, 1, 2, 3, 4, 5],
                "complexity": {"best": "O(V + E)", "average": "O(V + E)", "worst": "O(V + E)", "space": "O(V)"},
                "formula": "T(V, E) = O(|V| + |E|)",
                "pseudocode": [
                    "enqueue(Q, start); mark start visited",
                    "while Q is not empty:",
                    "  u = dequeue(Q)",
                    "  for each neighbor v of u:",
                    "    if v not visited: mark v; enqueue(Q, v)"
                ],
                "steps": [
                    {"step": 1, "text": "Enqueue start node A and mark it visited.", "highlight": "queue"},
                    {"step": 2, "text": "Dequeue front node and explore all unvisited neighbors level-by-level.", "highlight": "level"},
                    {"step": 3, "text": "Continue until the queue is empty and all reachable nodes are visited.", "highlight": "visited"}
                ]
            },
            "dfs": {
                "name": "Depth-First Search (DFS)",
                "category": "Graph Traversal",
                "defaultInput": [0, 1, 2, 3, 4, 5],
                "complexity": {"best": "O(V + E)", "average": "O(V + E)", "worst": "O(V + E)", "space": "O(V)"},
                "formula": "T(V, E) = O(|V| + |E|)",
                "pseudocode": [
                    "dfs(u):",
                    "  mark u visited",
                    "  for each neighbor v of u:",
                    "    if v not visited: dfs(v)"
                ],
                "steps": [
                    {"step": 1, "text": "Push start node A onto the recursion stack and mark visited.", "highlight": "stack"},
                    {"step": 2, "text": "Follow the first unvisited branch as deep as possible.", "highlight": "deep"},
                    {"step": 3, "text": "Backtrack when a dead-end is reached to explore remaining neighbors.", "highlight": "backtrack"}
                ]
            },
            "stack_queue": {
                "name": "Stack (LIFO) & Queue (FIFO) Operations",
                "category": "Data Structures",
                "defaultInput": [10, 25, 40, 55],
                "complexity": {"best": "O(1)", "average": "O(1)", "worst": "O(1)", "space": "O(n)"},
                "formula": "\\text{Push/Pop (Stack)} = O(1), \\quad \\text{Enqueue/Dequeue (Queue)} = O(1)",
                "pseudocode": [
                    "Stack.push(x): top++; S[top] = x",
                    "Stack.pop():   val = S[top]; top--; return val",
                    "Queue.enqueue(x): Q[rear++] = x",
                    "Queue.dequeue():  return Q[front++]"
                ],
                "steps": [
                    {"step": 1, "text": "Push/Enqueue inserts elements at the Top (Stack) or Rear (Queue).", "highlight": "insert"},
                    {"step": 2, "text": "Pop removes the most recent item (LIFO) while Dequeue removes the oldest item (FIFO).", "highlight": "remove"}
                ]
            }
        }
        spec = specs.get(algo_key, specs["bubble_sort"])
        return {
            "id": "algorithm_visualizer",
            "title": f"{spec['name']} — Step-by-Step Algorithm Execution",
            "subject": "Computer Science",
            "type": "algorithm_visualizer",
            "availableViews": ["algorithm", "chart"],
            "isIllustrative": True,
            "description": f"Interactive {spec['name']} execution with editable input, pseudocode line highlighting, step controls, and complexity analysis.",
            "defaultParams": {"speed": 1},
            "paramControls": [
                {"name": "speed", "label": "Playback Speed", "min": 0.5, "max": 2.0, "step": 0.5, "unit": "x"}
            ],
            "algorithmMeta": {
                "algorithmKey": algo_key,
                "name": spec["name"],
                "category": spec["category"],
                "defaultInput": spec["defaultInput"],
                "defaultTarget": spec.get("defaultTarget"),
                "complexity": spec["complexity"],
                "pseudocode": spec["pseudocode"]
            },
            "chartSpec": {
                "kind": "complexity_comparison",
                "title": f"{spec['name']} Asymptotic Growth vs Input Size (n)",
                "xLabel": "Input Size (n)",
                "yLabel": "Relative Operations"
            },
            "explanationSteps": spec["steps"],
            "formula": spec["formula"],
            "educationalVideos": [
                {"title": "VisuAlgo: Interactive Algorithm Visualizations", "source": "VisuAlgo", "url": "https://visualgo.net/en"}
            ]
        }

    def generate_dynamic_visual(self, topic: str, content: str = "", subject: str = "") -> Dict[str, Any]:
        """
        Visualization Decision Engine:
        Analyses the educational nature of the topic and content, chooses the best
        visualization family (flowchart, architecture, comparison, mindmap, timeline, math plot),
        and populates it with real data extracted from the student's uploaded material.
        """
        clean_topic = topic.strip() or "Study Concept"
        sub = subject.strip() if subject and subject not in ("Uploaded Material", "Subject") else "General Academics"
        t_low = (clean_topic + " " + content[:1200]).lower()
        extracted = self._extract_source_terms(content, clean_topic)
        nodes = extracted["nodes"]
        comparisons = extracted["comparisons"]
        data_points = extracted.get("data_points", [])

        # Choose the most appropriate visualization family
        available_views = ["diagram"]
        chart_spec = None
        is_illustrative = True

        if data_points and len(data_points) >= 3:
            is_illustrative = False
            chart_spec = {
                "kind": "source_bar_chart",
                "title": f"Values Extracted from {clean_topic}",
                "xLabel": "Category / Item",
                "yLabel": "Value",
                "data": data_points
            }
            available_views = ["diagram", "chart"]

        if any(k in t_low for k in ["vs ", "versus", "difference between", "compare", "comparison", "types of", "advantages", "disadvantages"]) and len(comparisons) >= 1:
            family = "comparison_matrix"
            v_type = "comparison_diagram"
            desc = f"Side-by-side comparison diagram illustrating the key distinctions and classifications in {clean_topic}."
            steps = [
                {"step": 1, "text": f"Compare primary dimension: {comparisons[0]['left']} vs {comparisons[0]['right']}.", "highlight": "comp0"},
                {"step": 2, "text": "Examine structural differences and use-cases across each category.", "highlight": "comp1"},
                {"step": 3, "text": "Synthesize when to apply each approach in exams and real problems.", "highlight": "summary"}
            ]
        elif any(k in t_low for k in ["architecture", "layer", "client", "server", "network", "database", "sql", "osi", "tcp", "kernel", "memory", "distributed", "cloud", "hardware"]):
            family = "architecture_diagram"
            v_type = "architecture_diagram"
            desc = f"Layered system architecture showing components and data flow for {clean_topic}."
            steps = [
                {"step": 1, "text": f"Interface / Input Layer: {nodes[0]}.", "highlight": "layer0"},
                {"step": 2, "text": f"Core Processing & Control Layer: {nodes[min(1, len(nodes)-1)]}.", "highlight": "layer1"},
                {"step": 3, "text": f"Storage / Output Layer: {nodes[min(2, len(nodes)-1)]}.", "highlight": "layer2"}
            ]
        elif any(k in t_low for k in ["algorithm", "scheduling", "process", "flowchart", "step", "sdlc", "lifecycle", "pipeline", "workflow", "round robin", "queue", "stack", "reaction"]):
            family = "flowchart_process"
            v_type = "flowchart_diagram"
            desc = f"Step-by-step operational flowchart tracing how {clean_topic} executes from start to finish."
            steps = [
                {"step": i + 1, "text": f"Stage {i + 1}: {n}", "highlight": f"node{i}"}
                for i, n in enumerate(nodes[:4])
            ]
        elif any(k in t_low for k in ["history", "evolution", "generation", "timeline", "era", "phase 1", "phase 2"]):
            family = "timeline_sequence"
            v_type = "timeline_diagram"
            desc = f"Sequential timeline mapping the progression of {clean_topic}."
            steps = [
                {"step": i + 1, "text": f"Phase {i + 1}: {n}", "highlight": f"phase{i}"}
                for i, n in enumerate(nodes[:4])
            ]
        elif any(k in t_low for k in ["graph", "linear", "exponential", "logarithm", "thermodynamic", "boyle", "charles", "entropy", "function", "slope"]):
            family = "math_function_plot"
            v_type = "math_graph"
            available_views = ["chart", "diagram"]
            if not chart_spec:
                chart_spec = {
                    "kind": "generic_function",
                    "title": f"Mathematical Relationship: {clean_topic}",
                    "xLabel": "Independent Variable (x)",
                    "yLabel": "Dependent Variable f(x)"
                }
            desc = f"Quantitative relationship plot modeling {clean_topic}."
            steps = [
                {"step": 1, "text": "Observe how the dependent variable responds as the independent variable increases.", "highlight": "curve"},
                {"step": 2, "text": "Adjust the scale parameter to inspect slope and rate of change.", "highlight": "slope"}
            ]
        else:
            family = "concept_mindmap"
            v_type = "mindmap_diagram"
            desc = f"Concept map connecting {clean_topic} to the core ideas and subtopics in your study material."
            steps = [
                {"step": i + 1, "text": f"Key Concept {i + 1}: {n}", "highlight": f"branch{i}"}
                for i, n in enumerate(nodes[:4])
            ]

        return {
            "id": "dynamic_concept_flow",
            "family": family,
            "title": f"{clean_topic} — Visual Model",
            "subject": sub,
            "type": v_type,
            "availableViews": available_views,
            "isIllustrative": is_illustrative,
            "chartSpec": chart_spec,
            "description": desc,
            "defaultParams": {"zoom": 1.0, "activeStage": 1},
            "paramControls": [
                {"name": "zoom", "label": "Diagram Zoom", "min": 0.8, "max": 1.4, "step": 0.1, "unit": "x"},
                {"name": "activeStage", "label": "Highlight Stage", "min": 1, "max": max(2, len(steps)), "step": 1, "unit": ""}
            ],
            "visualData": {
                "centerTopic": clean_topic,
                "nodes": nodes,
                "comparisons": comparisons
            },
            "explanationSteps": steps,
            "formula": f"\\text{{{clean_topic}}}",
            "educationalVideos": [
                {"title": f"Explore {clean_topic} on Khan Academy", "source": "Khan Academy", "url": f"https://www.khanacademy.org/search?page_search_query={clean_topic.replace(' ', '+')}"}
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

        # 6. Projectile Motion
        if any(k in t_topic for k in ["projectile", "trajectory", "parabolic motion", "range of projectile"]):
            return self.catalog["projectile_motion"]

        # 7. Human Blood Circulation / Heart
        if any(k in t_topic for k in ["blood circulation", "circulatory", "cardiac", "heart", "pulmonary", "systemic circulation"]):
            return self.catalog["blood_circulation"]

        # 8. Newton's Laws & Dynamics
        if any(k in t_topic for k in ["newton", "acceleration", "f = ma", "momentum"]):
            if "third" in t_topic or "action" in t_topic or "reaction" in t_topic:
                return self.catalog["newton_third_law"]
            return self.catalog["newton_second_law"]

        # 9. Calculus / Derivatives
        if any(k in t_topic for k in ["derivative", "calculus", "differentiation"]):
            return self.catalog["calculus_derivative"]

        # 10. Quadratic / Parabola
        if any(k in t_topic for k in ["quadratic", "parabola"]):
            return self.catalog["quadratic_function"]

        # 11. Algorithms & Data Structures (Dedicated Step-by-Step Execution)
        algo_map = [
            (["binary search"], "binary_search"),
            (["linear search", "sequential search"], "linear_search"),
            (["bubble sort"], "bubble_sort"),
            (["selection sort"], "selection_sort"),
            (["insertion sort"], "insertion_sort"),
            (["merge sort"], "merge_sort"),
            (["quick sort", "quicksort"], "quick_sort"),
            (["breadth first", "breadth-first", "bfs"], "bfs"),
            (["depth first", "depth-first", "dfs"], "dfs"),
            (["stack", "queue", "lifo", "fifo"], "stack_queue"),
            (["sorting algorithm", "sorting"], "bubble_sort"),
        ]
        for keys, algo_key in algo_map:
            if any(k in t_topic for k in keys):
                return self.build_algorithm_visual(algo_key)

        # 12. Chemistry / Bonding
        if any(k in t_topic for k in ["chemical bond", "covalent", "ionic bond", "molecule"]):
            return self.catalog["chemical_bonding"]

        # Secondary check in top 400 chars of content if topic was generic
        if any(k in t_all for k in ["projectile", "trajectory"]):
            return self.catalog["projectile_motion"]
        if any(k in t_all for k in ["blood circulation", "pulmonary", "ventricle", "atrium"]):
            return self.catalog["blood_circulation"]
        if any(k in t_all for k in ["sepm", "engineering research", "descriptive research"]):
            return self.catalog["sepm_engineering_research"]
        if any(k in t_all for k in ["dfa", "automata", "myhill", "nerode"]):
            return self.catalog["automata_dfa_minimization"]
        for keys, algo_key in algo_map:
            if any(k in t_all for k in keys):
                return self.build_algorithm_visual(algo_key)

        # DYNAMIC VISUAL FOR ANY OTHER TOPIC (SEPM, Architecture, Database, Operating Systems, etc.)!
        return self.generate_dynamic_visual(topic=topic, content=content, subject=subject)

    def get_visual_by_id(self, visual_id: str) -> Optional[Dict[str, Any]]:
        return self.catalog.get(visual_id)

    def list_all_visuals(self) -> List[Dict[str, Any]]:
        return list(self.catalog.values())

visual_service = VisualService()
