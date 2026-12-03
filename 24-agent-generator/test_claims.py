"""One test per claim of US 8,412,646 B2 (28 claims). Run: pytest -q test_claims.py
Claim wording is paraphrased; the test names say which claim each one checks."""
import random

import numpy as np
import pytest

import agentgen as ag

SPEC = {"task": "detect burst events in a noisy sensor stream with drift using labeled history"}
URI = "synthetic://sensor?seed=7&n=8000"

@pytest.fixture(scope="module")
def stream():
    return ag.read_uri(URI)

@pytest.fixture(scope="module")
def judge(stream):
    return ag.KnownAnswerJudge(stream, ag.Split(4000))

@pytest.fixture(scope="module")
def short_run(judge):
    return ag.generate(SPEC, judge, seed=3, term=ag.Termination(max_iterations=6, patience=100))

def some_agent(seed=0):
    cm = ag.canonical_model(SPEC); rng = random.Random(seed)
    while True:
        a = ag.seed_agent(cm, rng)
        if ag.valid(a, cm.allowed):
            return a

# -- apparatus ---------------------------------------------------------------

def test_c01_generator_maps_spec_iterates_adds_removes_and_selects(short_run):
    cm = ag.canonical_model(SPEC)
    assert "burst" in cm.task_concepts and "inverted_hammer" not in cm.allowed
    assert short_run.best is not None and short_run.reason
    # adding and removing transforms are both real moves on the grid
    rng = random.Random(0); a = some_agent()
    grew = any(len(list(ag.add_transform(a, rng, cm.allowed).genes())) > len(list(a.genes())) for _ in range(30))
    b = ag.add_transform(ag.add_transform(a, rng, cm.allowed), rng, cm.allowed)
    shrank = any(len(list(ag.remove_transform(b, rng, cm.allowed).genes())) < len(list(b.genes())) for _ in range(30))
    assert grew and shrank

def test_c02_data_acquisition_transform_reads_a_network_uri(stream):
    assert set(stream.channels) == {"A", "B"} and len(stream.channels["A"]) == 8000
    assert ag.ROW["harvest"].stage == "harvest"

def test_c03_integration_transforms_preprocess_the_harvested_data(stream):
    x = stream.channels["A"]
    y = ag.t_detrend(x, 0.005)
    assert abs(y.mean()) < abs(x.mean()) + 1e-9 or abs(y.mean()) < 0.5
    starts, W = ag.windows(ag.t_moving_avg(x, 5), 40)
    assert ag.f_energy(W, None).shape == (len(starts), 1)

ML = ["cart", "c45", "mars", "naive_bayes", "knn", "backprop", "genetic", "kmeans", "kohonen"]

@pytest.mark.parametrize("name", ML)
def test_c04_every_named_learning_algorithm_produces_a_result(name):
    rng = np.random.default_rng(0)
    X = np.vstack([rng.normal(0, 1, (80, 2)), rng.normal(3, 1, (80, 2))])
    y = np.r_[np.zeros(80, int), np.ones(80, int)]
    m = ag.make_learner(name, ag.ROW[name].variants[0]).fit(X, y)
    acc = (m.predict(X) == y).mean()
    assert acc > 0.8, f"{name} accuracy {acc:.2f}"

def test_c05_fitness_is_computed_from_the_result(judge):
    s = judge(some_agent())
    assert 0.0 <= s <= 1.0

def test_c06_known_answer_fitness_rewards_correct_and_punishes_wrong(stream):
    truth = stream.onsets
    assert ag.f1(truth, truth) == 1.0
    assert ag.f1(truth + 45, truth) == 0.0   # every guess off by more than the 30-sample tolerance

def test_c07_third_party_fitness_on_live_data(stream):
    ref = lambda st, sp: st.onsets[st.onsets >= sp.train_end]     # another agent's answer
    j = ag.ThirdPartyJudge(stream, ag.Split(4000), ref)
    assert 0.0 <= j(some_agent()) <= 1.0

def test_c08_third_party_can_be_a_human_operator(stream):
    asked = []
    human = lambda desc, ev: asked.append((desc, len(ev))) or 0.42
    j = ag.HumanJudge(stream, ag.Split(4000), ask=human)
    assert j(some_agent()) == 0.42 and asked and "harvest" in asked[0][0]

def test_c09_terminates_on_fitness_threshold(judge):
    r = ag.generate(SPEC, judge, seed=1, term=ag.Termination(fitness_threshold=0.3))
    assert r.reason == "fitness threshold"

def test_c10_terminates_when_fitness_stops_changing(judge):
    r = ag.generate(SPEC, judge, seed=1, term=ag.Termination(fitness_threshold=2, patience=2, min_change=0.5))
    assert r.reason == "fitness change below threshold"

def test_c11_terminates_on_iteration_limit(judge):
    r = ag.generate(SPEC, judge, seed=1, term=ag.Termination(fitness_threshold=2, max_iterations=2, patience=99))
    assert r.reason == "iteration limit" and len(r.history) == 2

def test_c12_candidates_live_on_a_grid_and_moves_traverse_it():
    cm = ag.canonical_model(SPEC); g = ag.Grid(cm.allowed); a = some_agent()
    b = ag.mutate(a, random.Random(1), cm.allowed)
    assert g.cells(a) != g.cells(b) or a.branches != b.branches

def test_c13_column_traversal_changes_a_variant():
    cm = ag.canonical_model(SPEC); a = some_agent()
    for s in range(50):
        b = ag.move_column(a, random.Random(s), cm.allowed)
        if b != a:
            diff = [(x, y) for x, y in zip(a.genes(), b.genes()) if x != y]
            assert len(diff) == 1 and diff[0][0][0] == diff[0][1][0]
            return
    pytest.fail("no column move found")

def test_c14_row_traversal_replaces_a_transform():
    cm = ag.canonical_model(SPEC); a = some_agent()
    for s in range(50):
        b = ag.move_row(a, random.Random(s), cm.allowed)
        diff = [(x, y) for x, y in zip(a.genes(), b.genes()) if x != y]
        if diff:
            assert diff[0][0][0] != diff[0][1][0]
            assert ag.ROW[diff[0][0][0]].stage == ag.ROW[diff[0][1][0]].stage
            return
    pytest.fail("no row move found")

# -- computer-readable medium -------------------------------------------------

def test_c15_canonical_model_then_construct_an_agent(short_run, stream):
    pred = ag.run_agent(short_run.best, ag.FeatureCache(stream), ag.Split(4000))
    assert isinstance(pred, np.ndarray)

def test_c16_modifications_are_guided_by_fitness(short_run):
    best = [h[4] for h in short_run.history]                      # best fitness, generation by generation
    assert all(b2 >= b1 for b1, b2 in zip(best, best[1:]))        # elitism: never lose the best
    assert best[-1] > best[0]                                     # and the search actually moved

def test_c17_threshold_termination_medium(judge):
    test_c09_terminates_on_fitness_threshold(judge)

def test_c18_change_threshold_termination_medium(judge):
    test_c10_terminates_when_fitness_stops_changing(judge)

def test_c19_grid_rows_are_transforms_columns_are_variants():
    g = ag.Grid(ag.canonical_model(SPEC).allowed)
    rows, cols = g.shape()
    assert rows == len(g.rows) and cols == max(len(ag.ROW[r].variants) for r in g.rows)

def test_c20_column_move_changes_a_parameter():
    test_c13_column_traversal_changes_a_variant()

def test_c21_row_move_replaces_a_transform():
    test_c14_row_traversal_replaces_a_transform()

def test_c22_structural_transform_changes_data_flow():
    cm = ag.canonical_model(SPEC); a = some_agent()
    a = ag.Agent(a.harvest, a.pre, a.window, (( ("moving_avg", 1), ("energy", 0)), (("std", 0),)),
                 (), (), a.learner, ())
    b = ag.rewire(a, random.Random(0), cm.allowed)
    assert set(a.edges()[1]) != set(b.edges()[1])

def test_c23_selection_uses_fitness(short_run):
    best_fit = ag.fitness(short_run.best_score, short_run.best)
    assert all(ag.fitness(s, a) <= best_fit + 1e-12 for a, s in short_run.evaluated.items())

# -- method ---------------------------------------------------------------

def test_c24_ontology_is_a_graph_and_drives_the_canonical_model():
    labeled = ag.canonical_model(SPEC)
    grouping = ag.canonical_model({"task": "group similar readings from a sensor stream"})
    assert "cart" in labeled.allowed and "kmeans" not in labeled.allowed
    assert "kmeans" in grouping.allowed and "cart" not in grouping.allowed

def test_c25_translation_to_executable_instructions_and_xml(short_run, stream):
    a = short_run.best
    ns = {}; exec(ag.translate(a), ns)
    built = ns["build_agent"](stream, 4000)
    direct = ag.run_agent(a, ag.FeatureCache(stream), ag.Split(4000))
    assert np.array_equal(built, direct)
    assert ag.from_xml(ag.to_xml(a)) == a and ag.from_json(ag.to_json(a)) == a

def test_c26_selected_set_has_acquisition_and_learning(short_run):
    assert ag.ROW[short_run.best.harvest[0]].stage == "harvest"
    assert ag.ROW[short_run.best.learner[0]].stage == "learner"

def test_c27_agent_is_a_graph_of_interconnected_transforms():
    a = some_agent()
    nodes, edges = a.edges()
    ids = {n for n, _ in nodes}
    assert all(s in ids and d in ids for s, d in edges)
    assert sum(1 for _, d in edges if d == "merge") == len(a.branches)

def test_c28_method_uses_the_grid():
    test_c19_grid_rows_are_transforms_columns_are_variants()

# -- preconditions the description insists on --------------------------------

def test_precondition_never_remove_the_only_harvest():
    a = some_agent()
    bad = ag.Agent(("detrend", 0), a.pre, a.window, a.branches, a.select, a.scale, a.learner, a.post)
    assert not ag.valid(bad)

def test_original_candidate_is_kept(short_run):
    assert short_run.original is not None and short_run.original in short_run.evaluated


def test_islands_search_independent_grid_regions_in_parallel():
    (region, best, score, evals), results = ag.islands(SPEC, URI, 4000, seed=1, budget=60, workers=3)
    assert {r[0] for r in results} == set(ag.REGIONS)
    for reg, a, s, e in results:
        assert a.learner[0] in ag.REGIONS[reg]                    # each island stayed in its region
    assert ag.fitness(score, best) == max(ag.fitness(r[2], r[1]) for r in results)  # keep the best island

def test_2026_search_is_reproducible(judge):
    t = ag.Termination(fitness_threshold=2, max_iterations=4, patience=99)
    r1 = ag.generate_2026(SPEC, judge, seed=5, term=t)
    r2 = ag.generate_2026(SPEC, judge, seed=5, term=t)
    assert r1.best == r2.best and r1.best_score == r2.best_score


def test_llm_schema_round_trips_a_real_agent():
    """The JSON shape Claude answers in (llm_generate.py) holds exactly the agents the grid can."""
    cm = ag.canonical_model(SPEC); a = some_agent()
    gene = lambda g: {"row": g[0], "variant": g[1]}
    obj = {"harvest": gene(a.harvest), "pre": [gene(g) for g in a.pre], "window": gene(a.window),
           "branches": [[gene(g) for g in b] for b in a.branches],
           "select": [gene(g) for g in a.select], "scale": [gene(g) for g in a.scale],
           "learner": gene(a.learner), "post": [gene(g) for g in a.post]}
    sch = ag.agent_schema(cm.allowed)
    assert set(obj) == set(sch["required"])
    assert a.learner[0] in sch["properties"]["learner"]["properties"]["row"]["enum"]
    assert "kmeans" not in sch["properties"]["learner"]["properties"]["row"]["enum"]   # pruned rows stay out
    assert ag._agent_from_obj(obj) == a
