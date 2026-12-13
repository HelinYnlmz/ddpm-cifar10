# DDPM on CIFAR-10

A from-scratch PyTorch implementation of Denoising Diffusion Probabilistic Models (Ho, Jain & Abbeel, NeurIPS 2020), trained on CIFAR-10 as a small-scale experiment.

## What is implemented

- **Forward process** `q(x_t | x_0)` in closed form, with a linear beta schedule (1e-4 to 0.02)
- **Reverse sampling** with fixed posterior variance
- **L_simple** loss: MSE between the true and predicted noise
- **U-Net** with residual blocks, GroupNorm, sinusoidal time embedding and skip connections (1.32M parameters)
- **EMA** of weights (decay 0.999) used for sampling

## Setup

- Steps `T = 300` (the paper uses 1000), batch size 128, Adam with learning rate 2e-4, 50 epochs
- Trained on Google Colab with a Tesla T4 GPU, roughly 1 to 1.5 hours

## Results

| Metric | Value |
|---|---|
| Loss (epoch 1 → 50) | 0.2208 → 0.0611 (72.3% decrease) |
| Pixel mean (generated vs. real) | 0.467 vs. 0.472 |
| Median distance between generated samples | 65.4 |

Generated samples, progressive denoising, latent interpolation and the loss curve are in [`sonuclar/`](sonuclar/).

## Limitations

- FID was not computed, so results are not directly comparable to the paper's FID 3.17.
- Unlike the paper, this model has no self-attention layer and no data augmentation.
- Training is 50 epochs (about 19.5k steps), which is far shorter than the paper's 800k steps.

## Running it

Open `DDPM_CIFAR10_Colab.ipynb` in Google Colab, select a T4 GPU under *Runtime → Change runtime type*, and run all cells. Keep the tab open during training. If training is interrupted, run the last cell again to resume from the checkpoint.

## Files

- `DDPM_CIFAR10_Colab.ipynb`: notebook (model, training, sampling)
- `ddpm-rapor.pdf`: project report
- `sonuclar/`: training outputs (figures and `loss.csv`)
