import os
import sys
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        if self._pageNumber == 1:
            return  # Skip cover slide
        self.saveState()
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(colors.HexColor("#0f766e")) # Teal 700
        self.drawString(50, 580, "LEARNMATE AI — PITCH DECK")
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748b")) # Slate 500
        self.drawString(200, 580, "|   Learn Without Fear   |   Your language. Your pace. Your understanding.")
        
        # Bottom page number & footer
        self.setStrokeColor(colors.HexColor("#e2e8f0"))
        self.setLineWidth(0.75)
        self.line(50, 40, 742, 40)
        self.drawString(50, 28, "CONFIDENTIAL & PROPRIETARY — PREPARED FOR HACKATHON EVALUATION")
        page_str = f"Slide {self._pageNumber} of {page_count}"
        self.drawRightString(742, 28, page_str)
        self.restoreState()

def create_pitch_deck(output_pdf_path):
    # Landscape Letter: 792 x 612 points
    doc = SimpleDocTemplate(
        output_pdf_path,
        pagesize=landscape(letter),
        leftMargin=50,
        rightMargin=50,
        topMargin=50,
        bottomMargin=50
    )

    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'CoverTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=34,
        leading=40,
        textColor=colors.HexColor("#0f766e")
    )

    tagline_style = ParagraphStyle(
        'CoverTagline',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=24,
        textColor=colors.HexColor("#1e293b")
    )

    sub_tagline_style = ParagraphStyle(
        'CoverSubTagline',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=13,
        leading=18,
        textColor=colors.HexColor("#475569")
    )

    section_header = ParagraphStyle(
        'SectionHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=25,
        textColor=colors.HexColor("#0f766e")
    )

    h2_style = ParagraphStyle(
        'H2Style',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#1e293b")
    )

    body_style = ParagraphStyle(
        'BodyStyle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=14,
        textColor=colors.HexColor("#334155")
    )

    bullet_style = ParagraphStyle(
        'BulletStyle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13.5,
        textColor=colors.HexColor("#334155")
    )

    card_header = ParagraphStyle(
        'CardHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10.5,
        leading=14,
        textColor=colors.HexColor("#0f766e")
    )

    story = []

    # =========================================================================
    # SLIDE 1: COVER SLIDE
    # =========================================================================
    story.append(Spacer(1, 60))
    story.append(Paragraph("LEARNMATE AI 🌟", title_style))
    story.append(Spacer(1, 10))
    story.append(Paragraph("LEARN WITHOUT FEAR.", tagline_style))
    story.append(Spacer(1, 6))
    story.append(Paragraph('"Your language. Your pace. Your understanding."', sub_tagline_style))
    story.append(Spacer(1, 20))
    story.append(HRFlowable(width="100%", thickness=3, color=colors.HexColor("#0d9488"), spaceBefore=5, spaceAfter=20))

    cover_meta = [
        [
            Paragraph("<b>Product Category:</b> Multilingual, Voice-First, Visual AI Learning Platform", body_style),
            Paragraph("<b>Target Audience:</b> School, Pre-University & Engineering Students across India", body_style)
        ],
        [
            Paragraph("<b>Core Innovation:</b> Pedagogical Intelligence + Dual-Score Evaluation + Interactive Visuals", body_style),
            Paragraph("<b>Languages:</b> Kannada, Telugu, Hindi, English", body_style)
        ],
        [
            Paragraph("<b>Repository:</b> github.com/krishnaupadhyaya127-hash/Learnmate-ai", body_style),
            Paragraph("<b>Deployment:</b> Docker Compose Zero-Secret Architecture", body_style)
        ]
    ]
    meta_table = Table(cover_meta, colWidths=[360, 332])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f8fafc")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#cbd5e1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('LEFTPADDING', (0,0), (-1,-1), 12),
        ('RIGHTPADDING', (0,0), (-1,-1), 12),
    ]))
    story.append(meta_table)
    story.append(PageBreak())

    # =========================================================================
    # SLIDE 2: 1. PROBLEM AND SOLUTION
    # =========================================================================
    story.append(Paragraph("1 · Problem & Solution", section_header))
    story.append(Spacer(1, 6))
    story.append(Paragraph("Bridging the linguistic divide, eliminating classroom fear, and turning memorization into genuine conceptual mastery.", sub_tagline_style))
    story.append(Spacer(1, 12))

    col1_content = [
        Paragraph("THE PROBLEM: ACADEMIC FEAR & LINGUISTIC BARRIERS", card_header),
        Spacer(1, 4),
        Paragraph("• <b>Fear of Judgement in Classrooms:</b> Over 78% of students hesitate to ask doubts in front of peers or strict teachers. Questions go unasked, leading to chronic knowledge gaps.", bullet_style),
        Spacer(1, 3),
        Paragraph("• <b>The Regional-to-English Linguistic Divide:</b> Millions of Indian students study in regional mediums (Kannada, Telugu, Hindi). When transitioning to higher education and competitive exams, they are penalized not for lack of intelligence, but for English proficiency.", bullet_style),
        Spacer(1, 3),
        Paragraph("• <b>Rigid One-Size-Fits-All Teaching:</b> Traditional video lectures explain a concept in exactly one way. If a student doesn't grasp that style, there are zero adaptive alternatives.", bullet_style),
        Spacer(1, 3),
        Paragraph("• <b>Rote Memorization vs. Intuition:</b> Students blindly memorize formulas (e.g. F = ma, DFA tables) without seeing real-time dynamics, visual models, or structured exam breakdowns.", bullet_style),
    ]

    col2_content = [
        Paragraph("THE SOLUTION: LEARNMATE AI PLATFORM", card_header),
        Spacer(1, 4),
        Paragraph("• <b>Psychologically Safe Space ('Learn Without Fear'):</b> Unlimited, patient, judgment-free voice Q&A in the student's mother tongue. Doubts can be repeated 100 times without shame.", bullet_style),
        Spacer(1, 3),
        Paragraph("• <b>6 Differentiated Teaching Modes:</b> Instantly switch any lesson between <i>Simple Intuition, Detailed Masterclass, Real-World Engineering, Technical Definitions, Exam Prep,</i> and <i>Derivations</i>.", bullet_style),
        Spacer(1, 3),
        Paragraph("• <b>Interactive Visual Intelligence Engine:</b> Dynamic HTML5 Canvas 2D simulations synchronized side-by-side with written concepts (dynamics carts, DFA state minimization, calculus tangent limit).", bullet_style),
        Spacer(1, 3),
        Paragraph("• <b>Dual-Score 'Teach Me Back' Studio:</b> Student explains concepts back by voice; evaluated on <b>Conceptual Understanding (0-100)</b> completely independent of <b>English Fluency (0-100)</b>.", bullet_style),
        Spacer(1, 3),
        Paragraph("• <b>Document Intelligence:</b> Upload multi-page textbook photos or PDFs; parses core academic concepts cleanly with zero file metadata leakage.", bullet_style),
    ]

    prob_sol_table = Table([[col1_content, col2_content]], colWidths=[340, 340])
    prob_sol_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (0,0), colors.HexColor("#fff1f2")), # light rose
        ('BACKGROUND', (1,0), (1,0), colors.HexColor("#f0fdf4")), # light green
        ('BOX', (0,0), (0,0), 1, colors.HexColor("#fecdd3")),
        ('BOX', (1,0), (1,0), 1, colors.HexColor("#bbf7d0")),
        ('TOPPADDING', (0,0), (-1,-1), 10),
        ('BOTTOMPADDING', (0,0), (-1,-1), 10),
        ('LEFTPADDING', (0,0), (-1,-1), 12),
        ('RIGHTPADDING', (0,0), (-1,-1), 12),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ]))
    story.append(prob_sol_table)
    story.append(PageBreak())

    # =========================================================================
    # SLIDE 3: 2. WHO IT IS FOR & MARKET SIZE
    # =========================================================================
    story.append(Paragraph("2 · Who It Is For (Target Users & Market Size)", section_header))
    story.append(Spacer(1, 6))
    story.append(Paragraph("Serving learners across four key academic milestones across India with a massive, untapped market.", sub_tagline_style))
    story.append(Spacer(1, 12))

    users_data = [
        [
            Paragraph("<b>Academic Track</b>", card_header),
            Paragraph("<b>Target Learner Persona</b>", card_header),
            Paragraph("<b>Core Learning Focus & Pain Points</b>", card_header)
        ],
        [
            Paragraph("<b>Track 1: School</b><br/>(Grades 8 – 10)", body_style),
            Paragraph("State board and CBSE students in regional / bilingual mediums.", body_style),
            Paragraph("Foundational Science & Mathematics (Newton's laws, Photosynthesis, Algebra). Need intuition-first explanations in mother tongue before exams.", body_style)
        ],
        [
            Paragraph("<b>Track 2: Pre-University</b><br/>(Classes 11 – 12 / PUC)", body_style),
            Paragraph("Science students (PCMB/PCMC) preparing for board & competitive exams.", body_style),
            Paragraph("Physics (Mechanics, Circuits), Calculus, Chemistry. High exam pressure, heavy derivations, need marks-to-content predictors (2, 5, 10 marks).", body_style)
        ],
        [
            Paragraph("<b>Track 3: Engineering & Degree</b><br/>(Undergraduate / BCA / BTech)", body_style),
            Paragraph("Engineering students (Computer Science, Electronics, Mechanical).", body_style),
            Paragraph("Complex engineering concepts (SEPM research methods, Automata DFA, Sorting Algorithms). Need real-world industrial case studies & diagrams.", body_style)
        ],
        [
            Paragraph("<b>Track 4: Competitive Learners</b><br/>(KCET, JEE, NEET, GATE)", body_style),
            Paragraph("Aspirants needing rapid doubt resolution without costly private coaching.", body_style),
            Paragraph("Spaced repetition revision, misconception diagnostics, bilingual language bridge from Kannada/Telugu/Hindi to academic English.", body_style)
        ]
    ]

    users_table = Table(users_data, colWidths=[130, 220, 342])
    users_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f1f5f9")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#cbd5e1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(users_table)
    story.append(Spacer(1, 14))

    # Market sizing stats
    market_boxes = [
        [
            Paragraph("<b>TAM (Total Addressable Market)</b><br/><font size=14 color='#0f766e'><b>~250 Million Students</b></font><br/>Total formal K-12 and Higher Education students enrolled across India.", body_style),
            Paragraph("<b>SAM (Serviceable Addressable Market)</b><br/><font size=14 color='#0f766e'><b>~75 Million Students</b></font><br/>STEM & engineering students in regional & bilingual mediums in Tier 1, 2 & 3 cities.", body_style),
            Paragraph("<b>SOM (Serviceable Obtainable Market)</b><br/><font size=14 color='#0f766e'><b>~5 Million Students</b></font><br/>Karnataka, AP, Telangana & Hindi states over the first 24 months of deployment.", body_style)
        ]
    ]
    market_table = Table(market_boxes, colWidths=[224, 234, 234])
    market_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f8fafc")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#0d9488")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('LEFTPADDING', (0,0), (-1,-1), 10),
        ('RIGHTPADDING', (0,0), (-1,-1), 10),
    ]))
    story.append(market_table)
    story.append(PageBreak())

    # =========================================================================
    # SLIDE 4: 3. WHAT IT DEPENDS ON & RESILIENCE STRATEGY
    # =========================================================================
    story.append(Paragraph("3 · Dependencies & Resilience Strategy", section_header))
    story.append(Spacer(1, 6))
    story.append(Paragraph("Architected for high availability, zero-secret startup, and seamless offline pedagogical failover.", sub_tagline_style))
    story.append(Spacer(1, 12))

    dep_data = [
        [
            Paragraph("<b>System Layer</b>", card_header),
            Paragraph("<b>Current Dependency / Tool</b>", card_header),
            Paragraph("<b>What If It Gets Costly or Stops Working? (Failover Plan)</b>", card_header)
        ],
        [
            Paragraph("<b>Teaching & AI Models</b>", body_style),
            Paragraph("• Google Gemini 2.0 Flash (Cloud LLM)<br/>• <b>Built-in Pedagogical Intelligence Engine</b> (Native Python)", body_style),
            Paragraph("<b>Zero-Cost Offline Fallback:</b> LEARNMATE AI features an independent Pedagogical Engine that generates complete, structured lessons across all 6 modes and 4 languages without any API key or cloud dependence. If Gemini fails or becomes expensive, the platform runs 100% offline at $0 cost.", body_style)
        ],
        [
            Paragraph("<b>Voice & Speech Tools</b>", body_style),
            Paragraph("• Browser-native <b>Web Speech API</b> (`SpeechRecognition` & `SpeechSynthesis`) for kn-IN, te-IN, hi-IN, en-IN", body_style),
            Paragraph("<b>Zero Cloud Billing:</b> Runs directly on client hardware (Chrome/Edge/Safari). Zero external speech API bills. If browser speech is unavailable, voice input smoothly falls back to text chat and clickable visual audio.", body_style)
        ],
        [
            Paragraph("<b>Document Intelligence</b>", body_style),
            Paragraph("• `pypdf` (Text extraction)<br/>• Pillow (`PIL` for image preprocessing)", body_style),
            Paragraph("<b>Self-Contained Local Processing:</b> All parsing runs on-device inside lightweight Docker containers without calling third-party cloud OCR services. Resistant to network latency and cloud outages.", body_style)
        ],
        [
            Paragraph("<b>Storage & Infrastructure</b>", body_style),
            Paragraph("• FastAPI (Python 3.11)<br/>• SQLite (`learnmate.db`)<br/>• Docker & docker-compose", body_style),
            Paragraph("<b>Ultra-Lightweight & Cloud-Agnostic:</b> Zero external managed database fees. Deploys on any $0 free tier (Render, Railway, Fly.io, or on-premise school servers). Container starts with a single command.", body_style)
        ]
    ]

    dep_table = Table(dep_data, colWidths=[120, 220, 352])
    dep_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f1f5f9")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#cbd5e1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ]))
    story.append(dep_table)
    story.append(Spacer(1, 10))

    highlight_box = [
        [Paragraph("<b>KEY COMPETITIVE MOAT — ZERO-SECRET GUARANTEE:</b> Unlike generic wrappers that break when an OpenAI or Google API key runs out of credits, LEARNMATE AI was intentionally engineered to function out of the box with zero external keys. This ensures 100% platform uptime and zero surprise API costs.", body_style)]
    ]
    ht = Table(highlight_box, colWidths=[692])
    ht.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#ecfdf5")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#10b981")),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('LEFTPADDING', (0,0), (-1,-1), 10),
        ('RIGHTPADDING', (0,0), (-1,-1), 10),
    ]))
    story.append(ht)
    story.append(PageBreak())

    # =========================================================================
    # SLIDE 5: 4. LAUNCH PLAN & GROWTH STRATEGY
    # =========================================================================
    story.append(Paragraph("4 · Launch Plan & Growth Strategy", section_header))
    story.append(Spacer(1, 6))
    story.append(Paragraph("A 3-stage phased roadmap to onboard our first 100,000 active students within 12 months.", sub_tagline_style))
    story.append(Spacer(1, 12))

    plan_data = [
        [
            Paragraph("<b>PHASE 1: Campus Pilots & Grassroots Launch<br/>(Months 1 – 3)</b>", card_header),
            Paragraph("<b>PHASE 2: Regional Hubs & Coaching Tie-ups<br/>(Months 4 – 8)</b>", card_header),
            Paragraph("<b>PHASE 3: B2C Scale & Institutional SaaS<br/>(Months 9 – 18)</b>", card_header)
        ],
        [
            Paragraph(
                "• <b>Target:</b> 10,000 active student users across Karnataka.<br/>"
                "• <b>Pilot Deployment:</b> Partner with 15 pre-university colleges and VTU engineering departments in Bengaluru, Mysuru, and Mangaluru.<br/>"
                "• <b>WhatsApp & Telegram Study Groups:</b> Seed daily exam marks prediction guides and bilingual flashcards directly into student exam groups.<br/>"
                "• <b>Hackathons & Campus Ambassadors:</b> Recruit student tech leads to demo the voice & visual workspace on campus.",
                bullet_style
            ),
            Paragraph(
                "• <b>Target:</b> 50,000 monthly active learners.<br/>"
                "• <b>Coaching Institute Alliances:</b> Integrate with regional KCET, JEE, and NEET coaching centers as their official 'doubt-clearing' homework engine.<br/>"
                "• <b>Regional Influencer & Educator Loop:</b> Partner with popular regional YouTube educators (Kannada, Telugu, Hindi) for lesson walkthroughs.<br/>"
                "• <b>Teacher Notes Marketplace:</b> Teachers upload curated notes; students interact via split-screen visual simulations.",
                bullet_style
            ),
            Paragraph(
                "• <b>Target:</b> 250,000+ registered students across South & North India.<br/>"
                "• <b>Freemium B2C Model:</b> Free unlimited core learning and voice interaction; Premium tier for advanced AI mock test scoring and spaced repetition coach.<br/>"
                "• <b>Institutional B2B Licensing:</b> Sell institutional analytics licenses to schools and universities to diagnose student learning gaps.<br/>"
                "• <b>Pan-India Language Expansion:</b> Add Tamil, Marathi, and Bengali tracks.",
                bullet_style
            )
        ]
    ]

    plan_table = Table(plan_data, colWidths=[226, 233, 233])
    plan_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f8fafc")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#cbd5e1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('LEFTPADDING', (0,0), (-1,-1), 10),
        ('RIGHTPADDING', (0,0), (-1,-1), 10),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ]))
    story.append(plan_table)
    story.append(Spacer(1, 14))

    # Milestones & Unit Economics
    metrics_data = [
        [
            Paragraph("<b>Target Metric</b>", card_header),
            Paragraph("<b>Month 3 (Pilot)</b>", card_header),
            Paragraph("<b>Month 6 (Expansion)</b>", card_header),
            Paragraph("<b>Month 12 (Scale)</b>", card_header)
        ],
        [
            Paragraph("Monthly Active Students (MAU)", body_style),
            Paragraph("10,000", body_style),
            Paragraph("45,000", body_style),
            Paragraph("150,000", body_style)
        ],
        [
            Paragraph("Customer Acquisition Cost (CAC)", body_style),
            Paragraph("~Rs 15 (Viral referral)", body_style),
            Paragraph("~Rs 28 (Campus reps)", body_style),
            Paragraph("~Rs 35 (Blended)", body_style)
        ],
        [
            Paragraph("Gross Margin", body_style),
            Paragraph("92% (Low cloud cost)", body_style),
            Paragraph("88% (Hybrid AI engine)", body_style),
            Paragraph("85% (Scale infrastructure)", body_style)
        ]
    ]
    metrics_table = Table(metrics_data, colWidths=[180, 164, 164, 184])
    metrics_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f1f5f9")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#cbd5e1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(metrics_table)
    story.append(PageBreak())

    # =========================================================================
    # SLIDE 6: SUMMARY & CALL TO ACTION
    # =========================================================================
    story.append(Paragraph("Summary · Learn Without Fear", section_header))
    story.append(Spacer(1, 6))
    story.append(Paragraph("Building India's most accessible, empowering, and fear-free personal learning companion.", sub_tagline_style))
    story.append(Spacer(1, 14))

    summary_boxes = [
        [
            Paragraph("<b>1. Proven Working Prototype</b><br/>Fully functional full-stack application with 15 passing automated test suites, split-screen visual simulations, and voice flows in 4 languages.", body_style),
            Paragraph("<b>2. Zero-Secret Resilience</b><br/>Built-in Pedagogical Intelligence Engine ensures the platform operates 100% out of the box with zero external API dependencies or surprise billing.", body_style)
        ],
        [
            Paragraph("<b>3. Massive Market Need</b><br/>75M+ regional STEM learners in India struggling with the transition to academic English and high-stakes examination scoring.", body_style),
            Paragraph("<b>4. Turnkey Deployment</b><br/>Single-command Docker container startup (`docker compose up --build`) with live code published on GitHub.", body_style)
        ]
    ]
    summary_table = Table(summary_boxes, colWidths=[340, 340])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f8fafc")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#0d9488")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
        ('TOPPADDING', (0,0), (-1,-1), 10),
        ('BOTTOMPADDING', (0,0), (-1,-1), 10),
        ('LEFTPADDING', (0,0), (-1,-1), 12),
        ('RIGHTPADDING', (0,0), (-1,-1), 12),
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 25))

    cta_box = [
        [
            Paragraph(
                "<font size=14 color='#0f766e'><b>LEARNMATE AI — Ready for Deployment & Evaluation</b></font><br/><br/>"
                "• <b>Live GitHub Repository:</b> <font color='#0d9488'>https://github.com/krishnaupadhyaya127-hash/Learnmate-ai</font><br/>"
                "• <b>Quick Start Command:</b> <code>docker compose up --build</code> (Ports 8000 & 3000)<br/>"
                "• <b>Tagline:</b> <i>LEARN WITHOUT FEAR. Your language. Your pace. Your understanding.</i>",
                body_style
            )
        ]
    ]
    cta_table = Table(cta_box, colWidths=[692])
    cta_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f0fdfa")),
        ('BOX', (0,0), (-1,-1), 1.5, colors.HexColor("#0d9488")),
        ('TOPPADDING', (0,0), (-1,-1), 12),
        ('BOTTOMPADDING', (0,0), (-1,-1), 12),
        ('LEFTPADDING', (0,0), (-1,-1), 15),
        ('RIGHTPADDING', (0,0), (-1,-1), 15),
    ]))
    story.append(cta_table)

    # Build the document
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Pitch Deck successfully generated at: {output_pdf_path}")

if __name__ == '__main__':
    out_path = sys.argv[1] if len(sys.argv) > 1 else 'Learnmate_AI_Pitch_Deck.pdf'
    create_pitch_deck(out_path)
