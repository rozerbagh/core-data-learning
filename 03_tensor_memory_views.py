import torch


def print_meta(name: str, t: torch.Tensor):
    print(
        f"{name}: shape={tuple(t.shape)}, stride={t.stride()}, "
        f"contiguous={t.is_contiguous()}, data_ptr={t.data_ptr()}"
    )


x = torch.arange(24).reshape(2, 3, 4)
print_meta("x", x)

# view(): metadata-only reshape (requires compatible memory layout)
x_view = x.view(6, 4)
print_meta("x_view", x_view)
print("x and x_view share memory:", x.data_ptr() == x_view.data_ptr())

# transpose/permute change indexing semantics (often non-contiguous)
x_t = x.transpose(1, 2)
print_meta("x_t", x_t)

# view() usually fails on non-contiguous tensors
try:
    bad = x_t.view(8, 3)
    print_meta("bad", bad)
except RuntimeError as e:
    print("view failed on non-contiguous tensor:", e)

# reshape can succeed by making a copy when needed
x_r = x_t.reshape(8, 3)
print_meta("x_r", x_r)
print("x_t and x_r share memory:", x_t.data_ptr() == x_r.data_ptr())

# Force contiguous then view
x_tc = x_t.contiguous()
print_meta("x_tc", x_tc)
x_tc_view = x_tc.view(8, 3)
print_meta("x_tc_view", x_tc_view)
