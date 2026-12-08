"""LexicHash and MinHash sketches and pair scores, written from the paper's description."""
import numpy as np

U64 = np.uint64


def kmer_ints(seq, k):
    """All k-mers of seq as integers, first base in the most significant bits (2 bits per base)."""
    n = len(seq) - k + 1
    if n <= 0:
        raise ValueError("read shorter than k")
    vals = np.zeros(n, dtype=U64)
    s = seq.astype(U64)
    for t in range(k):
        vals = (vals << U64(2)) | s[t:t + n]
    return vals


def lexichash_masks(rng, m, kmax):
    """m uniform random masks over ACGT, each stored as a 2*kmax bit integer."""
    return np.array([kmer_ints(rng.integers(0, 4, kmax, dtype=np.uint8), kmax)[0] for _ in range(m)], dtype=U64)


def lexichash_sketch(seq, masks, kmax):
    """Entry i is the kmax-mer x minimizing x XOR mask_i, i.e. lexicographically first under mask i."""
    x = kmer_ints(seq, kmax)
    return np.array([x[np.argmin(x ^ mk)] for mk in masks], dtype=U64)


def _bitlen32(v):
    return np.where(v > 0, np.frexp(v.astype(np.float64))[1], 0)


def match_lengths(a, b, kmax):
    """Longest common prefix, in bases, of each pair of kmax-mers (elementwise, broadcastable)."""
    x = (a ^ b) << U64(64 - 2 * kmax)
    hi = (x >> U64(32)).astype(np.uint32)
    lo = (x & U64(0xFFFFFFFF)).astype(np.uint32)
    lz = np.where(hi > 0, 32 - _bitlen32(hi), 64 - _bitlen32(lo))
    return np.minimum(lz // 2, kmax)


def _mix64(x):
    x = (x ^ (x >> U64(30))) * U64(0xBF58476D1CE4E5B9)
    x = (x ^ (x >> U64(27))) * U64(0x94D049BB133111EB)
    return x ^ (x >> U64(31))


def minhash_seeds(rng, m):
    return rng.integers(1, 2**63, m, dtype=np.int64).astype(U64)


def minhash_sketch(seq, seeds, k):
    """Entry i is min over k-mers of hash_i(kmer); hash_i is splitmix64 of kmer XOR seed_i."""
    x = kmer_ints(seq, k)
    with np.errstate(over="ignore"):
        return np.array([_mix64(x ^ s).min() for s in seeds], dtype=U64)


def pair_stats(sk_fwd, sk_rc, kind, kmax=32, top=(1,)):
    """Score every pair i < j: forward sketch of i against both orientations of j, best orientation kept.

    kind 'lexic' returns {f'top{t}': mean of the t largest per-mask match lengths}; top1 is the paper's max.
    kind 'minhash' returns {'jaccard': fraction of equal sketch entries}.
    """
    n = len(sk_fwd)
    i_idx, j_idx = np.triu_indices(n, k=1)
    out = {}
    if kind == "minhash":
        best = np.zeros(len(i_idx))
        for other in (sk_fwd, sk_rc):
            for lo in range(0, len(i_idx), 20000):
                sl = slice(lo, lo + 20000)
                v = (sk_fwd[i_idx[sl]] == other[j_idx[sl]]).mean(axis=1)
                best[sl] = np.maximum(best[sl], v)
        out["jaccard"] = best
        return out
    for t in top:
        out[f"top{t}"] = np.zeros(len(i_idx))
    for lo in range(0, len(i_idx), 20000):
        sl = slice(lo, lo + 20000)
        per_orient = {t: [] for t in top}
        for other in (sk_fwd, sk_rc):
            ml = np.sort(match_lengths(sk_fwd[i_idx[sl]], other[j_idx[sl]], kmax), axis=1)[:, ::-1]
            for t in top:
                per_orient[t].append(ml[:, :t].mean(axis=1))
        for t in top:
            out[f"top{t}"][sl] = np.maximum(per_orient[t][0], per_orient[t][1])
    return out
