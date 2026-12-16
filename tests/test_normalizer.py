
import pytest

from matcher.taxonomy.normalizer import extract_skills, load_taxonomy


def test_python_alias():
    result = extract_skills("I know Python3")
    assert result["canonical_skills"] == ["python"]


def test_nodejs_alias():
    result = extract_skills("I use NodeJS")
    assert result["canonical_skills"] == ["nodejs"]


def test_vue_alias():
    result = extract_skills("Vue 3 developer")
    assert result["canonical_skills"] == ["vue"]


def test_cpp_punctuation():
    result = extract_skills("I know C++")
    assert result["canonical_skills"] == ["cpp"]


def test_csharp_punctuation():
    result = extract_skills("I know C#")
    assert result["canonical_skills"] == ["csharp"]


def test_dotnet_punctuation():
    result = extract_skills("I work with .NET")
    assert result["canonical_skills"] == ["dotnet"]


def test_nodejs_dot_punctuation():
    result = extract_skills("Node.js is my backend skill")
    assert result["canonical_skills"] == ["nodejs"]


def test_sklearn_alias():
    result = extract_skills("I use sklearn")
    assert result["canonical_skills"] == ["scikit-learn"]


def test_postgresql_alias():
    result = extract_skills("I use PostgreSQL")
    assert result["canonical_skills"] == ["postgresql"]


def test_google_sheets_not_go():
    result = extract_skills("I use Google Sheets")
    assert "go" not in result["canonical_skills"]


def test_react_not_r():
    result = extract_skills("I develop applications using React")
    assert "react" in result["canonical_skills"]
    assert "r" not in result["canonical_skills"]


def test_go_standalone():
    result = extract_skills("I develop backend applications using Go")
    assert "go" in result["canonical_skills"]


def test_r_standalone():
    result = extract_skills("I use R language for statistics")
    assert "r" in result["canonical_skills"]


def test_duplicate_canonical_skill():
    result = extract_skills("Python Python3 python")
    assert result["canonical_skills"] == ["python"]


def test_empty_text():
    result = extract_skills("")
    assert result == {
        "canonical_skills": [],
        "matched_aliases": []
    }


def test_whitespace_text():
    result = extract_skills("     ")
    assert result["canonical_skills"] == []


def test_unknown_skill():
    result = extract_skills("I enjoy reading books")
    assert result["canonical_skills"] == []


def test_case_insensitive_matching():
    result = extract_skills("PYTHON and DOCKER")
    assert result["canonical_skills"] == ["docker", "python"]


def test_multiple_skills_sorted():
    result = extract_skills("Vue.js, Python, Docker, SQL")
    assert result["canonical_skills"] == [
        "docker",
        "python",
        "sql",
        "vue"
    ]


def test_raw_alias_preserved():
    result = extract_skills("I know Python3 and NodeJS")
    assert result["matched_aliases"] == ["Python3", "NodeJS"]


def test_aliases_preserve_multiple_occurrences():
    result = extract_skills("Python and Python3")
    assert result["canonical_skills"] == ["python"]
    assert len(result["matched_aliases"]) == 2


def test_go_not_inside_google():
    result = extract_skills("Google, Google Sheets and Google Cloud")
    assert "go" not in result["canonical_skills"]


def test_r_not_inside_react():
    result = extract_skills("ReactJS and React")
    assert "r" not in result["canonical_skills"]


def test_non_string_input():
    with pytest.raises(TypeError):
        extract_skills(None)


def test_taxonomy_has_required_counts():
    taxonomy = load_taxonomy()
    assert len(taxonomy) >= 60

    alias_count = sum(
        len(aliases)
        for aliases in taxonomy.values()
    )

    assert alias_count >= 80
