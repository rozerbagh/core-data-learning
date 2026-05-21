import math
import torch


def shape(name: str, x: torch.Tensor):
    print(f"{name}: {tuple(x.shape)}")


def self_attention(x: torch.Tensor):
    # x: [B, N, D]
    B, N, D = x.shape
    shape("Input x", x)

    # Learnable projection matrices (for demo; typically module params)
    W_q = torch.randn(D, D)
    W_k = torch.randn(D, D)
    W_v = torch.randn(D, D)

    # Q, K, V: [B, N, D]
    Q = torch.matmul(x, W_q)
    K = torch.matmul(x, W_k)
    V = torch.matmul(x, W_v)
    shape("Q", Q)
    shape("K", K)
    shape("V", V)

    # K^T over last two dims -> [B, D, N]
    K_t = K.transpose(-2, -1)
    shape("K^T", K_t)

    # Scores: [B, N, N]
    scores = torch.matmul(Q, K_t) / math.sqrt(D)
    shape("Scores", scores)

    # Attention weights: [B, N, N]
    weights = torch.softmax(scores, dim=-1)
    shape("Weights", weights)

    # Output: [B, N, D]
    out = torch.matmul(weights, V)
    shape("Output", out)

    return out


def main():
    torch.manual_seed(0)
    B, N, D = 2, 4, 8
    x = torch.randn(B, N, D)

    out = self_attention(x)
    print("\nVerification:")
    print("Expected output shape: (B, N, D) =", (B, N, D))
    print("Actual output shape:", tuple(out.shape))


if __name__ == "__main__":
    main()
