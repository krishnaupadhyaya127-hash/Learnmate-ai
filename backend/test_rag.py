import io
import uuid
from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen import canvas as rl_canvas
from fastapi.testclient import TestClient
from backend.main import app
from backend.services.rag_service import rag_service
from backend.services.vector_store_service import VectorStoreService
from backend.services.embedding_service import embedding_service

client = TestClient(app)


def _make_pdf(pages_text):
    buf = io.BytesIO()
    c = rl_canvas.Canvas(buf)
    for page_lines in pages_text:
        y = 750
        for line in page_lines:
            c.drawString(60, y, line)
            y -= 24
        c.showPage()
    c.save()
    return buf.getvalue()


def _make_img(lines):
    img = Image.new("RGB", (1200, 380), "white")
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 34)
    except Exception:
        font = ImageFont.load_default()
    y = 35
    for line in lines:
        d.text((35, y), line, fill="black", font=font)
        y += 52
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def run_all_15_rag_tests():
    print("=== RUNNING 15-SCENARIO PRODUCTION RAG TEST SUITE ===")

    # Register two isolated student accounts
    m1 = f"98{str(uuid.uuid4().int)[:8]}"
    m2 = f"97{str(uuid.uuid4().int)[:8]}"
    stu_a = client.post("/api/auth/register", json={"name": "Asha", "mobile_number": m1, "academic_level": "degree", "preferred_language": "kn"}).json()["profile"]
    stu_b = client.post("/api/auth/register", json={"name": "Vikram", "mobile_number": m2, "academic_level": "degree", "preferred_language": "hi"}).json()["profile"]
    uid_a, uid_b = stu_a["id"], stu_b["id"]

    # 1. Uploading a short PDF
    short_pdf = _make_pdf([[
        "Computer Science: Operating Systems",
        "1.1 Process Scheduling and CPU Management",
        "Round Robin scheduling assigns a fixed time quantum to each ready process in a circular queue.",
        "This prevents starvation and keeps interactive multitasking responsive."
    ]])
    r1 = client.post("/api/documents/upload", data={"user_id": uid_a}, files=[("files", ("os_short.pdf", short_pdf, "application/pdf"))])
    assert r1.status_code == 200, r1.text
    doc_short = r1.json()
    assert doc_short["readable"] is True and doc_short["chunkCount"] >= 1
    assert doc_short["indexingStatus"] == "ready"
    print(f"✓ Test 1 (Short PDF upload & RAG index): {doc_short['chunkCount']} chunks ready")

    # 2. Uploading a large textbook (12 pages across multiple sections)
    tb_pages = []
    for i in range(1, 13):
        tb_pages.append([
            f"CHAPTER {i}: DISTRIBUTED SYSTEMS MODULE {i}",
            f"Section {i}.1 Core Principles of Node {i}",
            f"Distributed consensus algorithms such as Raft and Paxos coordinate state replication across cluster node {i}.",
            f"Fault tolerance ensures system availability even when network partitions occur in partition group {i}.",
            f"Consistency equation: Quorum R + W > N for linearizable reads and writes in replica set {i}."
        ])
    large_pdf = _make_pdf(tb_pages)
    r2 = client.post("/api/documents/upload", data={"user_id": uid_a}, files=[("files", ("distributed_textbook.pdf", large_pdf, "application/pdf"))])
    doc_large = r2.json()
    assert doc_large["readable"] is True and doc_large["chunkCount"] >= 6
    print(f"✓ Test 2 (Large textbook 12 pages): {doc_large['chunkCount']} structure-aware chunks")

    # 3. Uploading multiple images representing consecutive pages
    img1 = _make_img(["Database Normalization First Normal Form", "1NF eliminates repeating groups so every cell holds atomic values."])
    img2 = _make_img(["Second Normal Form requires full functional dependency", "on the entire primary key without partial dependencies."])
    img3 = _make_img(["Third Normal Form removes transitive dependencies", "between non-key attributes for clean relational schemas."])
    r3 = client.post("/api/documents/upload", data={"user_id": uid_a}, files=[
        ("files", ("db1.png", img1, "image/png")),
        ("files", ("db2.png", img2, "image/png")),
        ("files", ("db3.png", img3, "image/png"))
    ])
    doc_imgs = r3.json()
    assert doc_imgs["readable"] is True and doc_imgs["totalPages"] == 3 and doc_imgs["chunkCount"] >= 1
    print(f"✓ Test 3 (3 consecutive images OCR + RAG): {doc_imgs['chunkCount']} chunks")

    # 4. Retrieving an exact keyword match
    kw_res = rag_service.retrieve(query="Round Robin time quantum", user_id=uid_a, document_id=doc_short["id"], top_k=3)
    assert kw_res["hasRelevantContent"] is True
    assert "round robin" in kw_res["contextText"].lower()
    assert len(kw_res["citations"]) >= 1
    print(f"✓ Test 4 (Exact keyword retrieval): {kw_res['citations'][0]['label']}")

    # 5. Retrieving a semantically related question with different wording
    sem_res = rag_service.retrieve(
        query="How does the system avoid one task hogging the processor forever?",
        user_id=uid_a,
        document_id=doc_short["id"],
        top_k=3
    )
    assert sem_res["hasRelevantContent"] is True
    assert "round robin" in sem_res["contextText"].lower() or "starvation" in sem_res["contextText"].lower()
    print(f"✓ Test 5 (Semantic retrieval with paraphrased query): score={sem_res['chunks'][0]['score']}")

    # 6. Asking in Kannada about an English document
    kn_lesson = client.post("/api/lessons/generate", json={
        "topic": doc_short["title"],
        "subject": "Computer Science",
        "academic_level": "degree",
        "language": "kn",
        "explanation_mode": "simple",
        "document_id": doc_short["id"],
        "user_id": uid_a
    }).json()
    assert len(kn_lesson.get("sources", [])) >= 1, "Expected RAG source citations on Kannada lesson!"
    assert any("\u0c80" <= ch <= "\u0cff" for ch in kn_lesson["content"])
    kn_doubt = client.post("/api/lessons/doubt", json={
        "lesson_id": kn_lesson["id"],
        "question": "CPU ಶೆಡ್ಯೂಲಿಂಗ್‌ನಲ್ಲಿ ಟೈಮ್ ಕ್ವಾಂಟಮ್ ಎಂದರೇನು?",
        "language": "kn",
        "user_id": uid_a
    }).json()
    assert len(kn_doubt.get("sources", [])) >= 1
    print(f"✓ Test 6 (Kannada query on English CS PDF): {kn_lesson['sources'][0]['label']}")

    # 7. Asking in Hindi about an English document
    hi_res = rag_service.retrieve(
        query="प्रोसेस शेड्यूलिंग में टाइम क्वांटम क्या करता है?",
        user_id=uid_a,
        document_id=doc_short["id"],
        language="hi",
        top_k=3
    )
    assert hi_res["hasRelevantContent"] is True
    assert "round robin" in hi_res["contextText"].lower() or "quantum" in hi_res["contextText"].lower()
    print(f"✓ Test 7 (Hindi cross-lingual retrieval on English PDF): score={hi_res['chunks'][0]['score']}")

    # 8. Generating questions from uploaded material (Voice Assessment RAG)
    quiz = client.get(f"/api/assessments/quiz?topic={doc_short['title']}&subject=Computer%20Science&language=kn&document_id={doc_short['id']}&user_id={uid_a}").json()
    assert quiz["totalQuestions"] > 0 and len(quiz.get("sources", [])) >= 1
    assert "newton" not in str(quiz).lower()
    print(f"✓ Test 8 (RAG-grounded Assessment in Kannada): {quiz['totalQuestions']} questions, {len(quiz['sources'])} citations")

    # 9. Using RAG in Language Bridge
    lb = client.get(f"/api/language-bridge?topic={doc_short['title']}&regional_language=kn&document_id={doc_short['id']}&user_id={uid_a}").json()
    assert len(lb["bilingualGlossary"]) >= 1 and len(lb.get("sources", [])) >= 1
    assert "inertia" not in str(lb).lower()
    print(f"✓ Test 9 (RAG-grounded Language Bridge): {[t['english'] for t in lb['bilingualGlossary']]}")

    # 10. Using RAG in Teach Me Back
    tb = client.post("/api/teach-back/evaluate", json={
        "user_id": uid_a,
        "topic": doc_short["title"],
        "subject": "Computer Science",
        "student_explanation": "Round Robin gives fixed time quantum to each process in circular queue so no process starves.",
        "input_language": "en",
        "document_id": doc_short["id"]
    }).json()
    assert tb["conceptualScore"] >= 60 and len(tb.get("sources", [])) >= 1
    print(f"✓ Test 10 (RAG-grounded Teach Me Back): conceptual={tb['conceptualScore']}, fluency={tb['fluencyScore']}")

    # 11. Restarting / reloading FAISS vector store from disk & verifying persistence
    reloaded_store = VectorStoreService()
    assert reloaded_store.get_index_info()["totalVectors"] > 0
    persisted_hits = reloaded_store.search_semantic("Round Robin scheduling", user_id=uid_a, document_id=doc_short["id"], top_k=2)
    assert len(persisted_hits) >= 1
    print(f"✓ Test 11 (FAISS disk persistence after reload): {reloaded_store.get_index_info()['totalVectors']} vectors persisted")

    # 13. Testing retrieval isolation between two different student accounts
    cross_hits = rag_service.retrieve(query="Round Robin scheduling", user_id=uid_b, document_id=doc_short["id"], top_k=3, include_system=False)
    assert cross_hits["hasRelevantContent"] is False and len(cross_hits["chunks"]) == 0
    cross_all = rag_service.retrieve(query="Round Robin time quantum", user_id=uid_b, top_k=3, include_system=False)
    assert all(c["user_id"] == uid_b for c in cross_all["chunks"])
    print("✓ Test 13 (Strict cross-user retrieval isolation): PASS")

    # 12. Deleting a document & confirming its chunks are no longer retrievable
    del_res = client.delete(f"/api/documents/{doc_short['id']}?user_id={uid_a}")
    assert del_res.status_code == 200 and del_res.json()["deleted"] is True
    after_del = rag_service.retrieve(query="Round Robin scheduling", user_id=uid_a, document_id=doc_short["id"], top_k=3, include_system=False)
    assert after_del["hasRelevantContent"] is False and len(after_del["chunks"]) == 0
    print(f"✓ Test 12 (Document deletion & FAISS vector removal): removed {del_res.json()['chunksRemoved']} chunks")

    # 14. Testing unavailable Gemini embedding API & local multilingual fallback
    orig_key = embedding_service.api_key
    embedding_service.set_api_key("invalid_api_key_for_fallback_test")
    fb_vecs, fb_meta = embedding_service.embed_documents(["Quantum mechanics wave function collapse."])
    embedding_service.set_api_key(orig_key)
    assert fb_meta["provider"] == "sentence_transformers" and fb_vecs.shape[1] == 384
    print(f"✓ Test 14 (Embedding API failure -> genuine local multilingual fallback): {fb_meta['model']}")

    # 15. Testing documents with no extractable educational content
    blank_img = Image.new("RGB", (600, 400), "white")
    b_buf = io.BytesIO()
    blank_img.save(b_buf, format="PNG")
    r15 = client.post("/api/documents/upload", data={"user_id": uid_a}, files=[("files", ("empty_page.png", b_buf.getvalue(), "image/png"))])
    assert r15.status_code == 200 and r15.json()["readable"] is False and r15.json()["status"] == "unreadable"
    print("✓ Test 15 (Unreadable/blank document rejected cleanly without hallucination): PASS")

    print("\n🎉 ALL 15 PRODUCTION RAG TESTS PASSED!")


if __name__ == "__main__":
    run_all_15_rag_tests()
