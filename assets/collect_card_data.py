"""Collects the numbers behind the project pictures by running the real project code.

python collect_card_data.py PATH_TO_XSAKE PATH_TO_IRON_SENTRY > card_data.json
The attention patterns and share prices are made up. What the code does with them is not.
"""
import json, os, sys, numpy as np
sys.path[:0] = sys.argv[1:3]
os.environ.setdefault('TELEGRAM_TOKEN', 'unused'); os.environ.setdefault('TELEGRAM_CHAT_ID', '0')   # config.py wants these on import
import jax.numpy as jnp
from kernels.hads.hads_pattern import build_hads_profile
from zscore_engine import ZScoreEngine

heads, seq = 8, 128
i = np.arange(seq)
logits = np.stack([-np.abs(i[:, None] - i[None]) / w for w in np.geomspace(1.2, 90, heads)])
att = np.exp(logits) / np.exp(logits).sum(-1, keepdims=True)
p = build_hads_profile([jnp.array(att[None])], seq, 8, window_size=1)
rng = np.random.default_rng(21)
common = np.cumsum(rng.normal(0, .009, 110))
gap = np.zeros(110)
for k in range(1, 110):
    gap[k] = .72 * gap[k - 1] + rng.normal(0, .007)
a, b = 120 * np.exp(common + gap), 95 * np.exp(common * .95)
e = ZScoreEngine('A', 'B')
sig = [e.update(x, y) for x, y in zip(a, b)]
json.dump(dict(sparsity=[round(float(s), 3) for s in p.head_sparsity],
               masks=np.asarray(p.block_masks).astype(int).tolist(),
               z=[[s.zscore, s.action] for s in sig if s]), sys.stdout)
