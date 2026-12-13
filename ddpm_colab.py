# -*- coding: utf-8 -*-
"""
DDPM Mini Deneyi - CIFAR-10
Makale: Ho, Jain, Abbeel (2020) "Denoising Diffusion Probabilistic Models"

Bu script, küçük bir U-Net ile CIFAR-10 üzerinde difüzyon modeli eğitir.
Google Colab (T4 GPU) için tasarlanmıştır; CPU'da da çalışır (yavaş olur).
Çıktılar: örnek görüntüler, aşamalı gürültü azaltma görseli, interpolasyon,
loss eğrisi ve loss.csv.
"""

# %% [1] GPU Kontrolü
import torch

print("PyTorch sürümü:", torch.__version__)
print("CUDA kullanılabilir:", torch.cuda.is_available())
if torch.cuda.is_available():
    print("GPU:", torch.cuda.get_device_name(0))
    torch.backends.cudnn.benchmark = True
else:
    print("!!! GPU bulunamadı. Menüden: Runtime > Change runtime type > T4 GPU seçin,"
          " sonra Runtime > Run all.")

# %% [2] Kütüphaneler ve Hiperparametreler
import os
import csv
import math
import time

import numpy as np
import matplotlib
matplotlib.use("Agg")  # görüntüleri pencere açmadan dosyaya kaydet
import matplotlib.pyplot as plt
import torchvision
from torch import nn
import torch.nn.functional as F
from torch.utils.data import DataLoader

try:
    from tqdm.auto import tqdm
except ImportError:
    tqdm = lambda it, **kw: it  # tqdm yoksa düz döngü

# ---- Hiperparametreler (değiştirebilirsin) ----
CONFIG = {
    "T_STEPS": 300,        # difüzyon adım sayısı (makalede 1000, mini deneyde 300)
    "BATCH": 128,          # mini-batch boyutu
    "EPOCHS": 50,          # epoch sayısı (süreyi uzatmak istersen 100 yapabilirsin)
    "LR": 2e-4,            # Adam öğrenme oranı (makale ile aynı)
    "BASE_CH": 32,         # U-Net taban kanal sayısı
    "CH_MULTS": (1, 2, 4), # her seviyede kanal çarpanı
    "T_DIM": 128,          # zaman gömmesi boyutu
    "EMA_DECAY": 0.999,    # ağırlık üstel hareketli ortalaması
    "SAMPLE_EVERY": 10,    # kaç epochta bir örnek üret
    "SAVE_EVERY": 10,      # kaç epochta bir checkpoint kaydet
    "SEED": 42,
}
IMG_SIZE = 32
CHANNELS = 3
OUT_DIR = "/content/ddpm_results"
DATA_ROOT = "/content/data"

# %% [3] Veri Seti (CIFAR-10)
import torchvision.transforms as T

def make_loader(batch, data_root, num_workers):
    # Görüntüler [0,1] -> [-1,1] aralığına ölçeklenir (standart DDPM ön işleme).
    # CIFAR-10 renkli (RGB) olduğu için her kanal ayrı ölçeklenir.
    transform = T.Compose([T.ToTensor(), T.Normalize((0.5, 0.5, 0.5), (0.5, 0.5, 0.5))])
    ds = torchvision.datasets.CIFAR10(
        root=data_root, train=True, download=True, transform=transform)
    loader = DataLoader(ds, batch_size=batch, shuffle=True,
                        num_workers=num_workers, drop_last=True)
    return ds, loader

# %% [4] İleri ve Geri Süreç (Difüzyon Matematiği)
class GaussianDiffusion:
    """Makaledeki Denklem (2)-(4) ve Algoritma 1-2'nin uygulaması."""

    def __init__(self, timesteps, device):
        self.timesteps = timesteps
        betas = torch.linspace(1e-4, 0.02, timesteps)          # doğrusal varyans programı
        alphas = 1.0 - betas
        alphas_cumprod = torch.cumprod(alphas, dim=0)
        alphas_cumprod_prev = torch.cat([torch.tensor([1.0]), alphas_cumprod[:-1]])

        self.betas = betas.to(device)
        self.alphas_cumprod = alphas_cumprod.to(device)
        # q(x_t | x_0) = N(x_t; sqrt(a_cum) x_0, (1 - a_cum) I)  ->  Denklem (4)
        self.sqrt_alphas_cumprod = torch.sqrt(alphas_cumprod).to(device)
        self.sqrt_one_minus_alphas_cumprod = torch.sqrt(1.0 - alphas_cumprod).to(device)
        # Ters süreç ortalaması için katsayılar (Algoritma 2)
        self.sqrt_recip_alphas = torch.sqrt(1.0 / alphas).to(device)
        # Sabit (öğrenilmeyen) ters süreç varyansı: beta_t * (1-a_cum_{t-1}) / (1-a_cum_t)
        self.posterior_variance = (
            betas * (1.0 - alphas_cumprod_prev) / (1.0 - alphas_cumprod)).to(device)

    def q_sample(self, x0, t, noise):
        """x0 görüntüsüne t adımına kadar gürültü ekle: Denklem (4)."""
        a = self.sqrt_alphas_cumprod[t][:, None, None, None]
        b = self.sqrt_one_minus_alphas_cumprod[t][:, None, None, None]
        return a * x0 + b * noise

    @torch.no_grad()
    def p_sample(self, model, x_t, t):
        """Tek bir ters adım: x_t -> x_{t-1} (Algoritma 2, sabit varyans)."""
        pred_noise = model(x_t, t)
        coef1 = self.sqrt_recip_alphas[t][:, None, None, None]
        coef2 = self.betas[t][:, None, None, None] / \
            self.sqrt_one_minus_alphas_cumprod[t][:, None, None, None]
        mean = coef1 * (x_t - coef2 * pred_noise)
        var = self.posterior_variance[t][:, None, None, None]
        mask = (t > 0).float()[:, None, None, None]  # t=0'da gürültü eklenmez
        return mean + mask * torch.sqrt(var) * torch.randn_like(x_t)

# %% [5] Sinir Ağı Mimarisi (U-Net)
def get_timestep_embedding(t, dim):
    """Sinüzoidal zaman gömmesi (Transformer pozisyon kodlaması gibi)."""
    half = dim // 2
    freqs = torch.exp(-math.log(10000.0) *
                      torch.arange(0, half, device=t.device, dtype=torch.float32) / half)
    args = t[:, None].float() * freqs[None, :]
    return torch.cat([torch.sin(args), torch.cos(args)], dim=-1)

class ResBlock(nn.Module):
    """Grup normalizasyonlu, zaman koşullu residual blok (makaledeki U-Net bloğu)."""

    def __init__(self, in_ch, out_ch, t_ch, dropout=0.1):
        super().__init__()
        self.norm1 = nn.GroupNorm(8, in_ch)
        self.conv1 = nn.Conv2d(in_ch, out_ch, 3, padding=1)
        self.norm2 = nn.GroupNorm(8, out_ch)
        self.conv2 = nn.Conv2d(out_ch, out_ch, 3, padding=1)
        self.dropout = nn.Dropout(dropout)
        self.t_proj = nn.Sequential(nn.SiLU(), nn.Linear(t_ch, out_ch))
        self.res = nn.Conv2d(in_ch, out_ch, 1) if in_ch != out_ch else nn.Identity()

    def forward(self, x, t_emb):
        h = self.conv1(F.silu(self.norm1(x)))
        h = h + self.t_proj(t_emb)[:, :, None, None]
        h = self.conv2(self.dropout(F.silu(self.norm2(h))))
        return h + self.res(x)

class Down(nn.Module):
    def __init__(self, in_ch, out_ch):
        super().__init__()
        self.conv = nn.Conv2d(in_ch, out_ch, 3, stride=2, padding=1)

    def forward(self, x):
        return self.conv(x)

class UNet(nn.Module):
    """32x32 renkli görüntüler için küçük U-Net (down: 32->16->8, up: 8->16->32)."""

    def __init__(self, in_ch=CHANNELS, base_ch=32, ch_mults=(1, 2, 4), t_dim=128):
        super().__init__()
        chs = [base_ch * m for m in ch_mults]
        t_ch = base_ch * 4
        self.t_dim = t_dim
        self.t_mlp = nn.Sequential(
            nn.Linear(t_dim, t_ch), nn.SiLU(), nn.Linear(t_ch, t_ch))

        self.inc = nn.Conv2d(in_ch, chs[0], 3, padding=1)
        self.downs = nn.ModuleList()
        ch = chs[0]
        for ch_next in chs[1:]:
            self.downs.append(nn.ModuleList([
                ResBlock(ch, ch, t_ch), ResBlock(ch, ch, t_ch), Down(ch, ch_next)]))
            ch = ch_next
        self.mid = nn.ModuleList([ResBlock(ch, ch, t_ch), ResBlock(ch, ch, t_ch)])

        self.ups = nn.ModuleList()
        for i in range(len(chs) - 2, -1, -1):
            ch_next = chs[i]
            self.ups.append(nn.ModuleList([
                nn.Sequential(nn.Upsample(scale_factor=2, mode="nearest"),
                              nn.Conv2d(ch, ch_next, 3, padding=1)),
                ResBlock(ch_next * 2, ch_next, t_ch),
                ResBlock(ch_next, ch_next, t_ch)]))
            ch = ch_next
        self.norm_out = nn.GroupNorm(8, chs[0])
        self.outc = nn.Conv2d(chs[0], in_ch, 3, padding=1)

    def forward(self, x, t):
        t_emb = self.t_mlp(get_timestep_embedding(t, self.t_dim))
        h = self.inc(x)
        skips = []
        for res1, res2, down in self.downs:
            h = res1(h, t_emb)
            h = res2(h, t_emb)
            skips.append(h)
            h = down(h)
        for res in self.mid:
            h = res(h, t_emb)
        for up, res1, res2 in self.ups:
            h = up(h)
            h = torch.cat([h, skips.pop()], dim=1)
            h = res1(h, t_emb)
            h = res2(h, t_emb)
        return self.outc(F.silu(self.norm_out(h)))

# %% [6] EMA ve Örnekleme / Görselleştirme Yardımcıları
class EMA:
    """Ağırlıkların üstel hareketli ortalaması (makalede örnek kalitesini artırır)."""

    def __init__(self, model, decay):
        self.model = model
        self.decay = decay
        self.shadow = {k: v.clone().detach() for k, v in model.state_dict().items()}

    @torch.no_grad()
    def update(self):
        for name, param in self.model.named_parameters():
            self.shadow[name].mul_(self.decay).add_(param, alpha=1.0 - self.decay)

    @torch.no_grad()
    def apply(self):
        self.model.load_state_dict(self.shadow)

@torch.no_grad()
def denoise_from(model, diffusion, x, device):
    """Verilen x_T gürültüsünden başlayıp tam ters süreci işlet: x_0 üret."""
    model.eval()
    n = x.shape[0]
    for t in reversed(range(diffusion.timesteps)):
        x = diffusion.p_sample(model, x,
                               torch.full((n,), t, device=device, dtype=torch.long))
    return x

@torch.no_grad()
def sample_grid(model, diffusion, device, n=64):
    model.eval()
    x = torch.randn(n, CHANNELS, IMG_SIZE, IMG_SIZE, device=device)
    return denoise_from(model, diffusion, x, device)

@torch.no_grad()
def progressive_denoise(model, diffusion, device, n=1):
    """Aşamalı gürültü azaltma: saf gürültüden görüntüye geçiş kareleri."""
    model.eval()
    x = torch.randn(n, CHANNELS, IMG_SIZE, IMG_SIZE, device=device)
    frames = [x.clone()]
    capture_every = max(1, diffusion.timesteps // 6)
    for t in reversed(range(diffusion.timesteps)):
        x = diffusion.p_sample(model, x,
                               torch.full((n,), t, device=device, dtype=torch.long))
        if t % capture_every == 0 and t > 0:
            frames.append(x.clone())
    frames.append(x.clone())
    return frames

@torch.no_grad()
def interpolate(model, diffusion, device, n=8):
    """İki gürültü vektörü arasında interpolasyon: gizli uzay analizi."""
    model.eval()
    xa = torch.randn(1, CHANNELS, IMG_SIZE, IMG_SIZE, device=device)
    xb = torch.randn(1, CHANNELS, IMG_SIZE, IMG_SIZE, device=device)
    lambdas = torch.linspace(0, 1, n, device=device)[:, None, None, None]
    x_t = (1 - lambdas) * xa + lambdas * xb
    out = denoise_from(model, diffusion, x_t, device)
    return [out[i][None] for i in range(n)]  # her panel (1,3,32,32)

def unnorm(imgs):
    return (imgs * 0.5 + 0.5).clamp(0, 1)

def save_grid(imgs, path, nrow=8):
    grid = torchvision.utils.make_grid(imgs, nrow=nrow, padding=2)
    grid = grid.permute(1, 2, 0).cpu().numpy()
    if grid.shape[-1] == 1:
        grid = grid[..., 0]
    plt.figure(figsize=(nrow, nrow))
    plt.imshow(grid, cmap="gray" if grid.ndim == 2 else None)
    plt.axis("off")
    plt.savefig(path, bbox_inches="tight", dpi=150)
    plt.close()

def save_strip(imgs, path):
    panels = [unnorm(im).cpu() for im in imgs]
    fig, axes = plt.subplots(1, len(panels), figsize=(2 * len(panels), 2))
    for ax, im in zip(axes, panels):
        if im.shape[1] == 1:  # gri görüntü
            ax.imshow(im[0, 0], cmap="gray", vmin=0, vmax=1)
        else:                 # renkli görüntü (C, H, W)
            ax.imshow(im[0].permute(1, 2, 0), vmin=0, vmax=1)
        ax.axis("off")
    plt.savefig(path, bbox_inches="tight", dpi=150)
    plt.close()

# %% [7] Eğitim Döngüsü
def train(epochs=None, batch=None, timesteps=None, base_ch=None, lr=None,
          sample_every=None, save_every=None, max_batches=None,
          out_dir=None, data_root=None, num_workers=0, seed=None):
    epochs = epochs or CONFIG["EPOCHS"]
    batch = batch or CONFIG["BATCH"]
    timesteps = timesteps or CONFIG["T_STEPS"]
    base_ch = base_ch or CONFIG["BASE_CH"]
    lr = lr if lr is not None else CONFIG["LR"]
    sample_every = sample_every or CONFIG["SAMPLE_EVERY"]
    save_every = save_every or CONFIG["SAVE_EVERY"]
    out_dir = out_dir or OUT_DIR
    data_root = data_root or DATA_ROOT
    seed = CONFIG["SEED"] if seed is None else seed

    torch.manual_seed(seed)
    np.random.seed(seed)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    os.makedirs(out_dir, exist_ok=True)
    print("Cihaz:", device)

    ds, loader = make_loader(batch, data_root, num_workers)
    print(f"Eğitim örneği: {len(ds)} | batch/epoch: {len(loader)}")

    diffusion = GaussianDiffusion(timesteps, device)
    model = UNet(base_ch=base_ch, ch_mults=CONFIG["CH_MULTS"],
                 t_dim=CONFIG["T_DIM"]).to(device)
    n_params = sum(p.numel() for p in model.parameters())
    print(f"Model parametre sayısı: {n_params/1e6:.2f}M")

    ema = EMA(model, CONFIG["EMA_DECAY"])
    opt = torch.optim.Adam(model.parameters(), lr=lr)

    # Kesintiden devam (checkpoint varsa)
    losses = []
    start_epoch = 0
    ckpt_path = os.path.join(out_dir, "checkpoint.pt")
    if os.path.exists(ckpt_path):
        ck = torch.load(ckpt_path, map_location=device)
        model.load_state_dict(ck["model"])
        ema.shadow = ck["ema"]
        opt.load_state_dict(ck["opt"])
        start_epoch = ck["epoch"]
        losses = ck["losses"]
        print(f"Checkpoint'ten devam: epoch {start_epoch}")

    model.train()
    for epoch in range(start_epoch, epochs):
        t0 = time.time()
        total = 0.0
        for i, (x, _) in enumerate(tqdm(loader, desc=f"Epoch {epoch+1}/{epochs}")):
            if max_batches and i >= max_batches:
                break
            x = x.to(device)
            b = x.shape[0]
            t = torch.randint(0, timesteps, (b,), device=device)
            noise = torch.randn_like(x)
            x_t = diffusion.q_sample(x, t, noise)          # ileri süreç
            pred = model(x_t, t)                            # gürültü tahmini
            loss = F.mse_loss(pred, noise)                  # L_simple (Denklem 14)
            opt.zero_grad()
            loss.backward()
            opt.step()
            ema.update()
            total += loss.item()
        avg = total / max(1, i + 1)
        losses.append(avg)
        elapsed = time.time() - t0
        eta = (epochs - epoch - 1) * elapsed / 60
        print(f"Epoch {epoch+1}: ortalama kayıp = {avg:.5f} "
              f"({elapsed:.1f}s, tahmini kalan ~{eta:.0f} dk)")

        if (epoch + 1) % sample_every == 0:
            ema.apply()
            imgs = sample_grid(model, diffusion, device, n=64)
            save_grid(unnorm(imgs), os.path.join(out_dir, f"samples_epoch_{epoch+1}.png"))
            model.train()

        if (epoch + 1) % save_every == 0 or epoch == epochs - 1:
            torch.save({"model": model.state_dict(), "ema": ema.shadow,
                        "opt": opt.state_dict(), "epoch": epoch + 1,
                        "losses": losses}, ckpt_path)

    # ---- Eğitim sonu analizleri ----
    ema.apply()
    model.eval()
    print("Son örnekler ve analizler üretiliyor...")
    imgs = sample_grid(model, diffusion, device, n=64)
    save_grid(unnorm(imgs), os.path.join(out_dir, "samples_grid.png"))

    frames = progressive_denoise(model, diffusion, device)
    save_strip(frames, os.path.join(out_dir, "progressive.png"))

    interp = interpolate(model, diffusion, device, n=8)
    save_strip(interp, os.path.join(out_dir, "interpolation.png"))

    with open(os.path.join(out_dir, "loss.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["epoch", "avg_loss"])
        w.writerows((i + 1, v) for i, v in enumerate(losses))

    plt.figure(figsize=(8, 5))
    plt.plot(range(1, len(losses) + 1), losses, marker="o", markersize=3)
    plt.xlabel("Epoch")
    plt.ylabel("Ortalama Kayıp (L_simple)")
    plt.title("DDPM Eğitim Kayıp Eğrisi (CIFAR-10)")
    plt.grid(True)
    plt.savefig(os.path.join(out_dir, "loss_curve.png"), dpi=150)
    plt.close()

    print("BİTTİ. Çıktılar:", out_dir)
    for f in sorted(os.listdir(out_dir)):
        print(" -", f)

# %% [8] Eğitimi Başlat
if __name__ == "__main__":
    train()
