"""Simulated long reads with known genome positions, so overlap ground truth is exact."""
import numpy as np

COMP = np.array([3, 2, 1, 0], dtype=np.uint8)  # A=0 C=1 G=2 T=3


def revcomp(seq):
    return COMP[seq[::-1]]


def mutate(seq, rng, p_sub, p_ins, p_del):
    """Apply independent per-base substitutions, deletions, and one-base insertions after a base."""
    u = rng.random(len(seq))
    sub = (u >= p_del) & (u < p_del + p_sub)
    base = np.where(sub, (seq + rng.integers(1, 4, len(seq))) % 4, seq).astype(np.uint8)
    keep = u >= p_del
    ins = rng.random(len(seq)) < p_ins
    count = keep.astype(np.int64) + ins
    out = np.empty(int(count.sum()), dtype=np.uint8)
    pos = np.cumsum(count) - count
    out[pos[keep]] = base[keep]
    ins_pos = pos[ins] + keep[ins]
    out[ins_pos] = rng.integers(0, 4, int(ins.sum()), dtype=np.uint8)
    return out


def simulate(seed, genome_len, n_reads, len_lo, len_hi, p_sub, p_ins, p_del):
    rng = np.random.default_rng(seed)
    genome = rng.integers(0, 4, genome_len, dtype=np.uint8)
    reads, spans = [], []
    for _ in range(n_reads):
        length = int(rng.integers(len_lo, len_hi + 1))
        start = int(rng.integers(0, genome_len - length + 1))
        frag = genome[start:start + length]
        if rng.random() < 0.5:
            frag = revcomp(frag)
        reads.append(mutate(frag, rng, p_sub, p_ins, p_del))
        spans.append((start, start + length))
    return reads, np.array(spans, dtype=np.int64)


def truth(spans, min_frac):
    """Pair (i, j), i < j, overlaps when a / (l1 + l2 - a) > min_frac, a = shared genome length."""
    s, e = spans[:, 0], spans[:, 1]
    i, j = np.triu_indices(len(spans), k=1)
    a = np.clip(np.minimum(e[i], e[j]) - np.maximum(s[i], s[j]), 0, None)
    frac = a / ((e[i] - s[i]) + (e[j] - s[j]) - a)
    return frac > min_frac
