"""
Acceptance tests for the LEARNMATE AI Concept-Aware Visual Learning Engine.
Covers the 7 core domains plus uploaded-document source-grounded dynamic chart extraction.
"""
from backend.services.visual_service import visual_service


def test_projectile_motion():
    v = visual_service.detect_visual_concept("Projectile Motion", "Range R = u^2 sin(2theta)/g", "Physics")
    assert v["id"] == "projectile_motion"
    assert v["availableViews"] == ["animation", "chart"]
    assert v["chartSpec"]["kind"] == "projectile_trajectory"
    assert "velocity" in v["defaultParams"] and "angle" in v["defaultParams"]


def test_differentiation():
    v = visual_service.detect_visual_concept("Differentiation and Tangent Slope", "Derivative f'(x)", "Mathematics")
    assert v["id"] == "calculus_derivative"
    assert "chart" in v["availableViews"]
    assert v["chartSpec"]["kind"] == "derivative_tangent"


def test_bubble_sort():
    v = visual_service.detect_visual_concept("Bubble Sort Algorithm", "Swap adjacent elements", "Computer Science")
    assert v["id"] == "algorithm_visualizer"
    assert v["algorithmMeta"]["algorithmKey"] == "bubble_sort"
    assert v["availableViews"] == ["algorithm", "chart"]
    assert len(v["algorithmMeta"]["pseudocode"]) >= 4
    assert v["algorithmMeta"]["complexity"]["worst"] == "O(n²)"


def test_binary_search():
    v = visual_service.detect_visual_concept("Binary Search on Sorted Array", "Divide search interval in half", "Computer Science")
    assert v["id"] == "algorithm_visualizer"
    assert v["algorithmMeta"]["algorithmKey"] == "binary_search"
    assert v["algorithmMeta"]["defaultTarget"] is not None
    assert v["algorithmMeta"]["complexity"]["average"] == "O(log n)"


def test_blood_circulation():
    v = visual_service.detect_visual_concept("Human Blood Circulation", "Pulmonary and systemic double circulation through heart", "Biology")
    assert v["id"] == "blood_circulation"
    assert "animation" in v["availableViews"]
    assert len(v["explanationSteps"]) == 4


def test_ohms_law():
    v = visual_service.detect_visual_concept("Ohm's Law", "Voltage V = I * R across a resistor", "Physics")
    assert v["id"] == "circuit_simulation"
    assert "animation" in v["availableViews"] and "chart" in v["availableViews"]
    assert v["chartSpec"]["kind"] == "ohms_law_vi"


def test_photosynthesis():
    v = visual_service.detect_visual_concept("Photosynthesis in Chloroplast", "Light reaction and Calvin cycle", "Biology")
    assert v["id"] == "photosynthesis_biology"
    assert "animation" in v["availableViews"] and "chart" in v["availableViews"]
    assert v["chartSpec"]["kind"] == "photosynthesis_rate"


def test_source_grounded_dynamic_chart():
    notes = """
    Thermal Efficiency Trials
    Trial 1: 42.5
    Trial 2: 58.0
    Trial 3: 71.2
    Trial 4: 84.6
    """
    v = visual_service.detect_visual_concept("Thermal Efficiency Trials", notes, "Mechanical Engineering")
    assert v["id"] == "dynamic_concept_flow"
    assert v["isIllustrative"] is False
    assert v["chartSpec"]["kind"] == "source_bar_chart"
    assert len(v["chartSpec"]["data"]) == 4
    assert "chart" in v["availableViews"]


def test_additional_algorithms():
    for topic, expected_key in [
        ("Quick Sort", "quick_sort"),
        ("Merge Sort", "merge_sort"),
        ("Selection Sort", "selection_sort"),
        ("Insertion Sort", "insertion_sort"),
        ("Linear Search", "linear_search"),
        ("Breadth-First Search BFS", "bfs"),
        ("Depth-First Search DFS", "dfs"),
        ("Stack and Queue", "stack_queue"),
    ]:
        v = visual_service.detect_visual_concept(topic, "", "Computer Science")
        assert v["id"] == "algorithm_visualizer", f"Failed for {topic}"
        assert v["algorithmMeta"]["algorithmKey"] == expected_key


if __name__ == "__main__":
    tests = [
        test_projectile_motion,
        test_differentiation,
        test_bubble_sort,
        test_binary_search,
        test_blood_circulation,
        test_ohms_law,
        test_photosynthesis,
        test_source_grounded_dynamic_chart,
        test_additional_algorithms,
    ]
    for t in tests:
        t()
        print(f"PASS: {t.__name__}")
    print(f"\nALL {len(tests)}/{len(tests)} VISUAL ENGINE ACCEPTANCE TESTS PASSED!")
