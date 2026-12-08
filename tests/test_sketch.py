import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
from lexisim import sim, sketch  # noqa: E402


def to_str(v, k):
    return "".join("ACGT"[(int(v) >> (2 * (k - 1 - t))) & 3] for t in range(k))


def test_match_lengths_against_string_prefix():
    rng = np.random.default_rng(0)
    for k in (8, 32):
        a = rng.integers(0, 4**k if k < 32 else 2**63, 500, dtype=np.uint64)
        b = a.copy()
        flip = rng.integers(0, k, 500)
        b ^= np.array([np.uint64(1) << np.uint64(2 * (k - 1 - f)) for f in flip], dtype=np.uint64)
        b[:50] = a[:50]
        got = sketch.match_lengths(a, b, k)
        for x, y, g in zip(a, b, got):
            sa, sb = to_str(x, k), to_str(y, k)
            want = next((t for t in range(k) if sa[t] != sb[t]), k)
            assert g == want


def test_lexichash_entry_is_lexicographic_first_under_mask():
    rng = np.random.default_rng(1)
    seq = rng.integers(0, 4, 300, dtype=np.uint8)
    k = 10
    masks = sketch.lexichash_masks(rng, 5, k)
    sk = sketch.lexichash_sketch(seq, masks, k)
    for mk, entry in zip(masks, sk):
        m = to_str(mk, k)
        def key(s):
            return "".join("ACGT"["ACGT".index(c) ^ "ACGT".index(d)] for c, d in zip(s, m))
        kmers = [to_str(v, k) for v in sketch.kmer_ints(seq, k)]
        assert to_str(entry, k) == min(kmers, key=key)


def test_identical_reads_score_kmax_and_minhash_one():
    rng = np.random.default_rng(2)
    r = rng.integers(0, 4, 500, dtype=np.uint8)
    other = rng.integers(0, 4, 500, dtype=np.uint8)
    reads = [r, r.copy(), other]
    masks = sketch.lexichash_masks(rng, 20, 32)
    f = np.stack([sketch.lexichash_sketch(x, masks, 32) for x in reads])
    b = np.stack([sketch.lexichash_sketch(sim.revcomp(x), masks, 32) for x in reads])
    s = sketch.pair_stats(f, b, "lexic", 32, (1, 5))
    assert s["top1"][0] == 32 and s["top5"][0] == 32
    assert s["top1"][1] < 32
    seeds = sketch.minhash_seeds(rng, 20)
    mf = np.stack([sketch.minhash_sketch(x, seeds, 12) for x in reads])
    mb = np.stack([sketch.minhash_sketch(sim.revcomp(x), seeds, 12) for x in reads])
    assert sketch.pair_stats(mf, mb, "minhash")["jaccard"][0] == 1.0


def test_reverse_complement_read_is_found():
    rng = np.random.default_rng(3)
    r = rng.integers(0, 4, 800, dtype=np.uint8)
    reads = [r, sim.revcomp(r)]
    masks = sketch.lexichash_masks(rng, 20, 32)
    f = np.stack([sketch.lexichash_sketch(x, masks, 32) for x in reads])
    b = np.stack([sketch.lexichash_sketch(sim.revcomp(x), masks, 32) for x in reads])
    assert sketch.pair_stats(f, b, "lexic", 32, (1,))["top1"][0] == 32


def test_mutate_zero_error_is_identity_and_truth_threshold():
    rng = np.random.default_rng(4)
    s = rng.integers(0, 4, 100, dtype=np.uint8)
    assert np.array_equal(sim.mutate(s, rng, 0, 0, 0), s)
    m = sim.mutate(s, rng, 0, 1.0, 0)
    assert len(m) == 200 and np.array_equal(m[::2], s)
    spans = np.array([[0, 100], [60, 160], [90, 190]])
    # (0,1): a=40, 40/160; (0,2): a=10, 10/190; (1,2): a=70, 70/130
    assert sim.truth(spans, 0.2).tolist() == [True, False, True]
