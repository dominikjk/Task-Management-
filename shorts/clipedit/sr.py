"""Real-ESRGAN general x4v3 (SRVGGNetCompact) on CPU, loaded from safetensors. upscale(PIL) -> PIL at 4x."""
import torch, torch.nn as nn, torch.nn.functional as F, numpy as np, os
from PIL import Image
from safetensors.torch import load_file
class SRVGG(nn.Module):
    def __init__(s, nf=64, nc=32, up=4):
        super().__init__(); s.up = up; L = [nn.Conv2d(3, nf, 3, 1, 1), nn.PReLU(nf)]
        for _ in range(nc): L += [nn.Conv2d(nf, nf, 3, 1, 1), nn.PReLU(nf)]
        L += [nn.Conv2d(nf, 3 * up * up, 3, 1, 1)]; s.body = nn.ModuleList(L); s.ps = nn.PixelShuffle(up)
    def forward(s, x):
        o = x
        for m in s.body: o = m(o)
        return s.ps(o) + F.interpolate(x, scale_factor=s.up, mode='nearest')
_m = None
def model():
    global _m
    if _m is None:
        _m = SRVGG(); _m.load_state_dict(load_file(os.path.expanduser('~/models/realesr-general-x4v3.safetensors'))); _m.eval()
        torch.set_num_threads(os.cpu_count())
    return _m
@torch.inference_mode()
def upscale(im):
    x = torch.from_numpy(np.asarray(im.convert('RGB'), dtype=np.float32) / 255).permute(2, 0, 1)[None]
    y = model()(x).clamp(0, 1)[0].permute(1, 2, 0).numpy()
    return Image.fromarray((y * 255 + .5).astype(np.uint8))

def sr_resize(fr, box, size, mix=.78):
    """Crop `box` (float source px) from frame, upscale x4 with the model, resize to `size`; blend a little plain Lanczos back in
    so the result keeps texture instead of looking painted."""
    import math
    x0, y0, x1, y1 = box; W, H = fr.size
    ix0, iy0 = max(0, math.floor(x0) - 2), max(0, math.floor(y0) - 2); ix1, iy1 = min(W, math.ceil(x1) + 2), min(H, math.ceil(y1) + 2)
    u = upscale(fr.crop((ix0, iy0, ix1, iy1)))
    a = u.resize(size, Image.LANCZOS, box=((x0 - ix0) * 4, (y0 - iy0) * 4, (x1 - ix0) * 4, (y1 - iy0) * 4))
    b = fr.resize(size, Image.LANCZOS, box=box)
    return Image.blend(b, a, mix)
