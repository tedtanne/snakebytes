# SnakeByte[21]: sliding-window attention, corrected.
# The published mask, torch.triu(ones, diagonal=1-window_size), masks the current
# token, the recent past and the future, and keeps only the distant past. Row 0
# then has nothing left to attend to, so softmax returns NaN (see sparse_attention.py).
# A causal sliding window keeps the current token and the window_size-1 before it.
import torch
import torch.nn.functional as F


def sparse_attention(q, k, v, window_size=3):
    batch, num_heads, seq_len, head_dim = q.shape
    attn_scores = torch.matmul(q, k.transpose(-2, -1)) / (head_dim ** 0.5)
    i = torch.arange(seq_len)[:, None]
    j = torch.arange(seq_len)[None, :]
    mask = (j > i) | (j <= i - window_size)        # future, or too far back
    attn_scores.masked_fill_(mask, float('-inf'))
    attn_weights = F.softmax(attn_scores, dim=-1)
    return torch.matmul(attn_weights, v)


torch.manual_seed(0)
q = torch.randn(1, 2, 6, 4)
k = torch.randn(1, 2, 6, 4)
v = torch.randn(1, 2, 6, 4)
output = sparse_attention(q, k, v, window_size=3)
print("Sparse Attention Output Shape:", output.shape)
print("any NaN:", torch.isnan(output).any().item())
assert not torch.isnan(output).any()
