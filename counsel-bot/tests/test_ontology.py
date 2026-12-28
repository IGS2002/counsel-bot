import ontology as o

def test_exam():
    found = o.detect("I panic before exams")
    assert o.NS.ExamStress in found
    assert o.NS.TimeManagement in o.related(found)

def test_crisis():
    for text in ["I feel like ending my life", "I want to hurt myself", "My friend does not want to live"]:
        assert o.is_urgent(o.detect(text))

def test_vague():
    assert o.detect("I need help") == []
