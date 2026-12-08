# Data and licenses

- Data: every read in this study is simulated by `src/lexisim/sim.py` (random genome of 1,000,000 bases, 12% per-base error, exact overlap ground truth). No third-party dataset is used or shipped.
- Paper: LexicHash, Greenberg, Ravi and Shomorony, Bioinformatics 2023, doi:10.1093/bioinformatics/btad652, CC BY (Europe PMC PMC10628434). Cited, with its reported numbers; the paper text and figures are not copied into public files.
- Upstream code: https://github.com/gcgreenberg/LexicHash at commit 39eb919 has no license. It was read only in a private folder; nothing from it is in this release.
- The NCTC reads the paper used were not downloaded for public use.
- Python dependencies (numpy, scikit-learn, pytest) keep their own licenses, pinned in `environment/uv.lock`.
- Site build tools (Vite MIT, TypeScript Apache-2.0) are not shipped in `website/dist/`.
- Our code and text: MIT, see LICENSE.
