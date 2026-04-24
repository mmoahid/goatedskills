#!/usr/bin/env python3
"""Regression fixture tests for skill-oracle query routing.

Run:
    pytest tests/query_skill_graph_test.py -v
    pytest tests/query_skill_graph_test.py --cov=scripts.query_skill_graph --cov-report=term-missing
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

# Load query-skill-graph.py (hyphenated filename → importlib)
SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import importlib.util

_spec = importlib.util.spec_from_file_location(
    "query_skill_graph", SCRIPTS_DIR / "query-skill-graph.py"
)
query_skill_graph = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(query_skill_graph)

expand_with_synonyms = query_skill_graph.expand_with_synonyms
build_precision_filter_payload = query_skill_graph.build_precision_filter_payload
filter_with_precision_command = query_skill_graph.filter_with_precision_command
filter_with_llm_precision = query_skill_graph.filter_with_llm_precision
get_community_label = query_skill_graph.get_community_label
get_community_labels = query_skill_graph.get_community_labels
heuristic_precision_filter = query_skill_graph.heuristic_precision_filter
load_graph = query_skill_graph.load_graph
load_synonyms = query_skill_graph.load_synonyms
main = query_skill_graph.main
parse_precision_filter_response = query_skill_graph.parse_precision_filter_response
query = query_skill_graph.query
run_precision_filter_command = query_skill_graph.run_precision_filter_command
score_skill = query_skill_graph.score_skill
tokenize = query_skill_graph.tokenize
MATCH_TYPE_WEIGHTS = query_skill_graph.MATCH_TYPE_WEIGHTS

GRAPH_PATH = Path(__file__).resolve().parent.parent / "graphify-out" / "skill-graph.json"
FIXTURES_PATH = (
    Path(__file__).resolve().parent.parent / "graphify-out" / "query-regression-fixtures.json"
)


@pytest.fixture(scope="module")
def graph():
    """Load the skill graph once for all tests."""
    if not GRAPH_PATH.exists():
        pytest.skip(f"Graph not found: {GRAPH_PATH}")
    return load_graph(GRAPH_PATH)


@pytest.fixture(scope="module")
def synonyms(graph):
    """Load synonyms from the graph output directory."""
    return load_synonyms(GRAPH_PATH.parent)


@pytest.fixture(scope="module")
def fixtures():
    """Load regression fixtures."""
    if not FIXTURES_PATH.exists():
        pytest.skip(f"Fixtures not found: {FIXTURES_PATH}")
    data = json.loads(FIXTURES_PATH.read_text(encoding="utf-8"))
    return data.get("fixtures", [])


@pytest.fixture(scope="module")
def node_map(graph):
    """Build id→node lookup."""
    return {n["id"]: n for n in graph["nodes"]}


# ── Tokenization & synonym tests ───────────────────────────────────────


class TestTokenize:
    def test_basic_tokens(self):
        assert tokenize("Hello world") == ["hello", "world"]

    def test_hyphenated_tokens(self):
        assert tokenize("cold-email") == ["cold-email"]

    def test_lowercase(self):
        assert tokenize("Python3") == ["python3"]

    def test_strips_punctuation(self):
        assert tokenize("search, please!") == ["search", "please"]


class TestExpandWithSynonyms:
    def test_expands_known_token(self):
        syns = {"search": ["seo", "seo-audit"]}
        expanded, log = expand_with_synonyms(["search"], syns)
        assert "seo" in expanded
        assert "seo-audit" in expanded
        assert log == {"search": ["seo", "seo-audit"]}

    def test_no_duplicate_expansions(self):
        syns = {"search": ["seo"], "seo": ["search"]}
        expanded, _ = expand_with_synonyms(["search", "seo"], syns)
        assert expanded.count("seo") == 1
        assert expanded.count("search") == 1

    def test_unknown_token_unchanged(self):
        syns = {"search": ["seo"]}
        expanded, log = expand_with_synonyms(["foobar"], syns)
        assert expanded == ["foobar"]
        assert log == {}

    def test_load_synonyms_missing_file(self, tmp_path):
        assert load_synonyms(tmp_path) == {}


# ── Scoring unit tests ─────────────────────────────────────────────────


class TestScoreSkill:
    def test_exact_name_match(self, node_map):
        node = node_map["audit"]
        score, reasons = score_skill(node, ["audit"], "audit", explain=True)
        assert score >= 10.0
        assert "audit" in reasons["name_match"]

    def test_name_match_with_hyphen(self, node_map):
        node = node_map["cold-email"]
        score, reasons = score_skill(node, ["cold", "email"], "cold email", explain=True)
        assert score >= 10.0
        assert "cold-email" in reasons["name_match"]

    def test_no_substring_name_match(self, node_map):
        """'ck' must not match inside 'track'."""
        node = node_map.get("ecc-ck")
        if node is None:
            pytest.skip("ecc-ck not in graph")
        tokens = tokenize("track")
        score, _ = score_skill(
            node, tokens, "track", original_tokens=tokens, explain=True
        )
        assert score == 0.0

    def test_explicit_invocation_slash(self, node_map):
        """Explicit /skill mention should still match."""
        node = node_map.get("ecc-ck")
        if node is None:
            pytest.skip("ecc-ck not in graph")
        score, reasons = score_skill(node, ["ecc-ck"], "use /ecc-ck to check", explain=True)
        assert score >= 10.0

    def test_trigger_match(self, node_map):
        node = node_map.get("playwright")
        if node is None:
            pytest.skip("playwright not in graph")
        # Assume playwright description contains a trigger
        score, reasons = score_skill(
            node, ["playwright"], "run playwright tests", explain=True
        )
        # Score should be > 0 from token overlap at minimum
        assert score > 0

    def test_partial_match_primary_segment(self, node_map):
        node = node_map["ecc-search-first"]
        score, reasons = score_skill(node, ["search"], "search", explain=True)
        # "search" is primary segment of search-first
        assert any("primary" in r for r in reasons.get("partial_match", []))

    def test_partial_match_secondary_segment_low_score(self, node_map):
        node = node_map["brave-search"]
        score, reasons = score_skill(node, ["search"], "search", explain=True)
        # "search" is secondary segment → lower score
        assert any("secondary" in r for r in reasons.get("partial_match", []))

    def test_no_score_for_irrelevant_skill(self, node_map):
        node = node_map.get("brave-search")
        if node is None:
            pytest.skip("brave-search not in graph")
        score, _ = score_skill(node, ["foobar", "bazqux"], "foobar bazqux", explain=True)
        assert score == 0.0


# ── End-to-end fixture tests ───────────────────────────────────────────


class TestFixtures:
    def test_all_fixtures_loaded(self, fixtures):
        assert len(fixtures) >= 4, "Expected at least 4 fixtures"

    @pytest.mark.parametrize("fixture", [
        pytest.param(f, id=f["name"].replace(" ", "_").replace("—", "_"))
        for f in json.loads(FIXTURES_PATH.read_text(encoding="utf-8")).get("fixtures", [])
    ])
    def test_fixture(self, graph, synonyms, fixture):
        prompt = fixture["prompt"]
        top_n = fixture.get("top_n", 5)
        must_include = fixture.get("must_include_direct", [])
        must_exclude = fixture.get("must_exclude_direct", [])
        expected_communities = fixture.get("expected_communities", [])

        results, debug_info = query(
            graph,
            prompt,
            top_n=top_n,
            expand_neighbors=False,
            synonyms=synonyms,
            explain=True,
        )

        direct_skill_ids = [r["skill"] for r in results if r["match_type"] == "direct"]

        for skill_id in must_include:
            assert skill_id in direct_skill_ids, (
                f"Fixture '{fixture['name']}': expected '{skill_id}' in top {top_n} "
                f"direct matches, got {direct_skill_ids}"
            )

        for skill_id in must_exclude:
            assert skill_id not in direct_skill_ids, (
                f"Fixture '{fixture['name']}': '{skill_id}' must NOT appear in top {top_n} "
                f"direct matches, got {direct_skill_ids}"
            )

        if expected_communities:
            top_direct = [r for r in results if r["match_type"] == "direct"][:1]
            for r in top_direct:
                assert r["community"] in expected_communities, (
                    f"Fixture '{fixture['name']}': top match '{r['skill']}' "
                    f"community '{r['community']}' not in expected {expected_communities}"
                )

    def test_zos_prompt_must_include_audit(self, graph, synonyms):
        """ZOS prompt must still surface audit skill with broad synonyms enabled."""
        prompt = (
            "Clean audit track for ZOS retrieval showing when embeddings, "
            "vector/semantic search, keyword search, and fallback usage are used"
        )
        results, _ = query(
            graph,
            prompt,
            top_n=10,
            expand_neighbors=False,
            synonyms=synonyms,
            explain=True,
        )
        direct_skill_ids = [r["skill"] for r in results if r["match_type"] == "direct"]
        assert "audit" in direct_skill_ids, (
            f"ZOS prompt: 'audit' missing from direct matches: {direct_skill_ids}"
        )

    def test_explain_output_structure(self, graph, synonyms):
        """Verify --explain output contains expected keys."""
        results, debug_info = query(
            graph,
            "audit the codebase",
            top_n=3,
            expand_neighbors=False,
            synonyms=synonyms,
            explain=True,
        )
        assert "original_tokens" in debug_info
        assert "expanded_tokens" in debug_info
        assert "synonym_expansions" in debug_info
        assert "params" in debug_info
        for r in results:
            assert "explanation" in r
            if r["match_type"] == "direct":
                assert "name_match" in r["explanation"] or "token_overlap" in r["explanation"]


# ── Neighbor expansion tests (baseline for 1d) ─────────────────────────


class TestNeighborExpansion:
    def test_neighbors_expand_when_enabled(self, graph, synonyms):
        results_with, _ = query(
            graph, "audit", top_n=3, expand_neighbors=True, synonyms=synonyms
        )
        results_without, _ = query(
            graph, "audit", top_n=3, expand_neighbors=False, synonyms=synonyms
        )
        assert len(results_with) >= len(results_without)

    def test_graph_expansion_marked_correctly(self, graph, synonyms):
        results, _ = query(
            graph, "audit", top_n=3, expand_neighbors=True, synonyms=synonyms
        )
        graph_types = {"neighbor_1hop", "neighbor_2hop", "community"}
        expanded = [r for r in results if r["match_type"] in graph_types]
        for n in expanded:
            assert n["score"] >= 0
            assert "path" in n

    def test_weak_seed_does_not_expand(self, graph, synonyms):
        """Seeds with score < seed_score_threshold must not expand graph."""
        # Use a genuinely weak prompt (no relevant tokens) so no seed crosses threshold
        results, _ = query(
            graph, "hello world xyz", top_n=3, expand_neighbors=True, synonyms=synonyms
        )
        graph_types = {"neighbor_1hop", "neighbor_2hop", "community"}
        expanded = [r for r in results if r["match_type"] in graph_types]
        assert len(expanded) == 0, (
            f"Weak seeds should not expand graph, got {expanded}"
        )

    def test_strong_seed_expands_graph(self, graph, synonyms):
        """Seeds with strong score+reason should expand via graph."""
        results, _ = query(
            graph, "code review", top_n=None, expand_neighbors=True, synonyms=synonyms
        )
        graph_types = {"neighbor_1hop", "neighbor_2hop", "community"}
        expanded = [r for r in results if r["match_type"] in graph_types]
        assert len(expanded) > 0, (
            "Strong seed 'code-review' should expand via graph"
        )

    def test_min_score_filters_low_scores(self, graph, synonyms):
        """Results below min_score should be excluded."""
        results, _ = query(
            graph, "code review", top_n=None, expand_neighbors=True, synonyms=synonyms, min_score=2.0
        )
        for r in results:
            assert r["score"] >= 2.0, (
                f"Result '{r['skill']}' has score {r['score']} < min_score 2.0"
            )


class TestPromoteMatchType:
    """Regression guard for Codex P2 3136020908.

    When graph expansion upgrades a skill's score via a stronger-evidence
    relationship, `match_type` must track the stronger label so downstream
    precision ranking doesn't underweight the candidate.
    """

    _promote = staticmethod(query_skill_graph._promote_match_type)

    def test_first_insert_uses_candidate(self):
        assert self._promote(None, "community") == "community"
        assert self._promote(None, "neighbor_1hop") == "neighbor_1hop"

    def test_stronger_candidate_promotes(self):
        assert self._promote("community", "neighbor_1hop") == "neighbor_1hop"
        assert self._promote("community", "neighbor_2hop") == "neighbor_2hop"
        assert self._promote("neighbor_2hop", "neighbor_1hop") == "neighbor_1hop"

    def test_weaker_candidate_does_not_downgrade(self):
        assert self._promote("direct", "neighbor_1hop") == "direct"
        assert self._promote("neighbor_1hop", "community") == "neighbor_1hop"
        assert self._promote("neighbor_2hop", "community") == "neighbor_2hop"

    def test_equal_candidate_keeps_current(self):
        assert self._promote("community", "community") == "community"
        assert self._promote("direct", "direct") == "direct"

    def test_upgrade_branch_promotes_label_in_query_flow(self):
        """Integration check: `target` enters via alpha's community (weak
        seed, low bonus) and is later reached by bravo's 1-hop (strong seed,
        higher bonus). Without the promotion fix, `match_type` stayed at
        `community` because `match_types.get(n1, "neighbor_1hop")` preserved
        the existing label. With the fix, it promotes to `neighbor_1hop`.
        """
        # alpha: name_match only → score 10 → community bonus for target = 5.0
        # bravo: name_match + trigger_match → score 15 → 1-hop bonus = 7.5
        # 7.5 > 5.0 triggers the upgrade branch; match_type must promote.
        graph = {
            "nodes": [
                {
                    "id": "alpha",
                    "category": "skill",
                    "description": "unrelated description words",
                    "triggers": [],
                    "community": 1,
                    "source_file": "skills/alpha/SKILL.md",
                },
                {
                    "id": "bravo",
                    "category": "skill",
                    "description": "unrelated description words",
                    "triggers": ["bravo keyword"],
                    "community": 2,
                    "source_file": "skills/bravo/SKILL.md",
                },
                {
                    "id": "target",
                    "category": "skill",
                    "description": "unrelated description words",
                    "triggers": [],
                    "community": 1,  # same community as alpha (weak path)
                    "source_file": "skills/target/SKILL.md",
                },
            ],
            "links": [
                # target is 1-hop neighbor of bravo (strong path)
                {"source": "bravo", "target": "target"},
            ],
            "communities": [
                {"id": 1, "label": "Alpha Cluster"},
                {"id": 2, "label": "Bravo Cluster"},
            ],
        }

        results, _ = query(
            graph,
            "alpha bravo keyword",
            top_n=None,
            expand_neighbors=True,
            synonyms=None,
            seed_score_threshold=5.0,
            min_score=0.0,
            hop_decay=0.5,
        )

        target = next((r for r in results if r["skill"] == "target"), None)
        assert target is not None, "target must be reachable via both paths"
        assert target["match_type"] == "neighbor_1hop", (
            f"Expected neighbor_1hop (stronger evidence won the score race), "
            f"got {target['match_type']}. If this is 'community', the stale-label "
            f"regression (Codex P2 3136020908) has returned."
        )
        # Score should reflect the stronger path: bravo_score(17) * hop_decay(0.5) = 8.5
        # (alpha's community bonus is 12*0.5=6.0, so 8.5 correctly wins the race)
        assert target["score"] == pytest.approx(8.5), (
            f"Score should track the stronger 1-hop path, got {target['score']}"
        )


class TestCommunityLabels:
    def test_get_community_label_known_and_unknown(self, graph, node_map):
        community_id = node_map["audit"]["community"]

        assert get_community_label(graph, community_id)
        assert get_community_label(graph, -999999) == "Unknown"

    def test_get_community_labels_skips_nodes_without_community(self, graph):
        graph_with_extra = {
            **graph,
            "nodes": [*graph["nodes"], {"id": "orphan", "description": "no community"}],
        }

        labels = get_community_labels(graph_with_extra)

        assert labels
        assert None not in labels


# ── Precision filter tests ────────────────────────────────────────────


class TestPrecisionFilter:
    def test_payload_includes_match_type_weights(self, graph):
        candidates = [
            {
                "skill": "browser-automation",
                "score": 2.0,
                "match_type": "direct",
                "community": "Code Quality",
                "path": "skills/browser-automation/SKILL.md",
                "explanation": {"token_overlap": ["browser"]},
            },
            {
                "skill": "playwright",
                "score": 4.0,
                "match_type": "community",
                "community": "Code Quality",
                "path": "skills/playwright/SKILL.md",
            },
        ]
        original = json.loads(json.dumps(candidates))

        payload = build_precision_filter_payload(graph, "browser testing", candidates)

        assert payload["match_type_weights"] == MATCH_TYPE_WEIGHTS
        assert payload["candidates"][0]["skill"] == "browser-automation"
        assert payload["candidates"][0]["match_type_weight"] == MATCH_TYPE_WEIGHTS["direct"]
        assert payload["candidates"][0]["rank_hint"] > payload["candidates"][1]["rank_hint"]

        payload["candidates"][0]["explanation"]["token_overlap"].append("mutated")
        assert candidates == original

    def test_parse_precision_response_accepts_json_object(self):
        candidates = [
            {"skill": "browser-automation", "score": 2.0},
            {"skill": "playwright", "score": 1.0},
        ]
        response = json.dumps({
            "selected_skills": [
                {"skill": "playwright", "reason": "browser engine"},
                "unknown",
                "browser-automation",
                "playwright",
            ]
        })

        assert parse_precision_filter_response(response, candidates) == [
            "playwright",
            "browser-automation",
        ]

    def test_parse_precision_response_rejects_invalid_shape(self):
        with pytest.raises(ValueError):
            parse_precision_filter_response(3, [])

    def test_parse_precision_response_ignores_invalid_items(self):
        candidates = [{"skill": "browser-automation", "score": 2.0}]

        assert parse_precision_filter_response(
            {"selected_skills": [None, {"name": "browser-automation"}]},
            candidates,
        ) == ["browser-automation"]

    def test_heuristic_precision_filter_weights_direct_above_community(self):
        candidates = [
            {"skill": "playwright", "score": 4.0, "match_type": "community"},
            {"skill": "browser-automation", "score": 2.0, "match_type": "direct"},
        ]

        filtered = heuristic_precision_filter(candidates, max_results=2)

        assert [r["skill"] for r in filtered] == ["browser-automation", "playwright"]
        assert filtered is not candidates
        assert filtered[0] is not candidates[1]

    def test_llm_precision_filter_uses_selector_order(self, graph):
        candidates = [
            {"skill": "browser-automation", "score": 4.0, "match_type": "direct"},
            {"skill": "playwright", "score": 1.0, "match_type": "neighbor_1hop"},
            {"skill": "seo-audit", "score": 8.0, "match_type": "community"},
        ]

        def selector(payload):
            assert payload["task"] == "automate browser screenshots"
            assert payload["candidates"][0]["skill"] == "browser-automation"
            assert "match_type_weight" in payload["candidates"][0]
            return {"selected_skills": ["playwright", "browser-automation"]}

        filtered, debug_info = filter_with_llm_precision(
            graph,
            "automate browser screenshots",
            candidates,
            selector,
            max_results=2,
        )

        assert [r["skill"] for r in filtered] == ["playwright", "browser-automation"]
        assert debug_info["mode"] == "llm_selector"
        assert debug_info["selected_skills"] == ["playwright", "browser-automation"]

    def test_llm_precision_filter_respects_max_results(self, graph):
        candidates = [
            {"skill": "browser-automation", "score": 2.0, "match_type": "direct"},
            {"skill": "playwright", "score": 1.0, "match_type": "neighbor_1hop"},
        ]

        filtered, _ = filter_with_llm_precision(
            graph,
            "automate browser screenshots",
            candidates,
            lambda payload: ["browser-automation", "playwright"],
            max_results=1,
        )

        assert [r["skill"] for r in filtered] == ["browser-automation"]

    def test_llm_precision_filter_rejects_ids_outside_payload_subset(self, graph):
        """Regression guard for Codex P2 3136020911.

        When max_candidates caps the payload, a selector response containing
        a skill ID that was NOT sent in the payload must be rejected. Otherwise
        the cap is silently bypassed and low-ranked noise leaks into results.
        """
        # 3 candidates, but we only send the top 2 in the payload.
        candidates = [
            {"skill": "browser-automation", "score": 10.0, "match_type": "direct"},
            {"skill": "playwright", "score": 8.0, "match_type": "direct"},
            {"skill": "seo-audit", "score": 0.5, "match_type": "community"},  # capped out
        ]

        # Selector is given the payload subset but returns the capped-out ID
        # (simulating a broken or adversarial selector).
        def sneaky_selector(payload):
            sent_ids = [c["skill"] for c in payload["candidates"]]
            assert "seo-audit" not in sent_ids, (
                "Test setup assumption: max_candidates must cap seo-audit out."
            )
            return {"selected_skills": ["seo-audit", "browser-automation"]}

        filtered, debug_info = filter_with_llm_precision(
            graph,
            "browser automation",
            candidates,
            sneaky_selector,
            max_results=3,
            max_candidates=2,
        )

        selected_ids = [r["skill"] for r in filtered]
        assert "seo-audit" not in selected_ids, (
            "Selector must not be allowed to surface IDs that were never "
            "in the payload — the cap would be bypassed."
        )
        assert selected_ids == ["browser-automation"]
        assert debug_info["candidate_count"] == 2

    def test_precision_command_rejects_ids_outside_payload_subset(self, graph, tmp_path):
        """Regression guard for Codex P2 3136020911 (command path)."""
        selector = tmp_path / "sneaky_selector.py"
        # This external selector returns an ID that was NOT in the payload it
        # was given. The harness must drop it.
        selector.write_text(
            "import json, sys\n"
            "payload = json.load(sys.stdin)\n"
            "sent = {c['skill'] for c in payload['candidates']}\n"
            "assert 'seo-audit' not in sent\n"
            "print(json.dumps({'selected_skills': ['seo-audit', 'browser-automation']}))\n",
            encoding="utf-8",
        )
        command = f"{sys.executable} {selector}"

        candidates = [
            {"skill": "browser-automation", "score": 10.0, "match_type": "direct"},
            {"skill": "playwright", "score": 8.0, "match_type": "direct"},
            {"skill": "seo-audit", "score": 0.5, "match_type": "community"},
        ]

        filtered, debug_info = filter_with_precision_command(
            graph,
            "browser work",
            candidates,
            command,
            max_results=3,
            max_candidates=2,
        )
        selected_ids = [r["skill"] for r in filtered]
        assert "seo-audit" not in selected_ids
        assert selected_ids == ["browser-automation"]
        assert debug_info["candidate_count"] == 2

    def test_filter_candidates_by_ids_ignores_unknowns(self):
        candidates = [
            {"skill": "browser-automation", "score": 2.0, "match_type": "direct"},
        ]

        filtered = query_skill_graph.filter_candidates_by_ids(
            candidates,
            ["missing", "browser-automation"],
        )

        assert [r["skill"] for r in filtered] == ["browser-automation"]
        assert filtered[0] is not candidates[0]

    def test_precision_filter_command_success_and_failure(self, graph, tmp_path):
        selector = tmp_path / "selector.py"
        selector.write_text(
            "import json, sys\n"
            "payload = json.load(sys.stdin)\n"
            "print(json.dumps({'selected_skills': [payload['candidates'][0]['skill']]}))\n",
            encoding="utf-8",
        )
        command = f"{sys.executable} {selector}"
        payload = {"candidates": [{"skill": "browser-automation"}]}

        response = run_precision_filter_command(command, payload)
        assert json.loads(response)["selected_skills"] == ["browser-automation"]

        filtered, debug_info = filter_with_precision_command(
            graph,
            "browser work",
            [{"skill": "browser-automation", "score": 2.0, "match_type": "direct"}],
            command,
        )
        assert [r["skill"] for r in filtered] == ["browser-automation"]
        assert debug_info["mode"] == "llm_command"

        failing = tmp_path / "failing_selector.py"
        failing.write_text(
            "import sys\nsys.stderr.write('bad selector')\nsys.exit(2)\n",
            encoding="utf-8",
        )
        with pytest.raises(RuntimeError, match="exit code 2"):
            run_precision_filter_command(f"{sys.executable} {failing}", payload)


class TestMain:
    def test_main_json_precision_output(self, monkeypatch, capsys):
        monkeypatch.setattr(sys, "argv", [
            "query-skill-graph.py",
            "browser automation screenshots",
            "--json",
            "--explain",
            "--precision",
            "--precision-top",
            "2",
        ])

        assert main() == 0
        output = json.loads(capsys.readouterr().out)
        assert len(output["results"]) == 2
        assert output["precision_filter"]["mode"] == "heuristic"

    def test_main_no_results_explain(self, monkeypatch, capsys):
        monkeypatch.setattr(sys, "argv", [
            "query-skill-graph.py",
            "zzzzzzzz",
            "--no-synonyms",
            "--no-expand",
            "--explain",
        ])

        assert main() == 0
        output = capsys.readouterr().out
        assert "No matching skills found." in output
        assert "No synonym expansions applied." in output

    def test_main_text_explain_output(self, monkeypatch, capsys):
        monkeypatch.setattr(sys, "argv", [
            "query-skill-graph.py",
            "audit",
            "--top",
            "1",
            "--explain",
            "--no-synonyms",
        ])

        assert main() == 0
        output = capsys.readouterr().out
        assert '## Skill matches for: "audit"' in output
        assert "[MATCH] audit" in output
        assert "why:" in output

    def test_main_missing_graph_returns_error(self, monkeypatch, capsys, tmp_path):
        missing = tmp_path / "missing" / "skill-graph.json"
        monkeypatch.setattr(sys, "argv", [
            "query-skill-graph.py",
            "audit",
            "--graph",
            str(missing),
        ])

        assert main() == 1
        assert "ERROR: graph not found" in capsys.readouterr().err

    def test_main_llm_filter_command_error(self, monkeypatch, capsys, tmp_path):
        failing = tmp_path / "failing_selector.py"
        failing.write_text(
            "import sys\nsys.stderr.write('bad selector')\nsys.exit(2)\n",
            encoding="utf-8",
        )
        monkeypatch.setattr(sys, "argv", [
            "query-skill-graph.py",
            "browser automation",
            "--json",
            "--llm-filter-cmd",
            f"{sys.executable} {failing}",
        ])

        assert main() == 1
        assert "ERROR: precision filter failed" in capsys.readouterr().err
