# -*- coding: utf-8 -*-
"""
ddpm_colab.py dosyasını # %% hücre işaretlerine göre bölüp
Google Colab notebook'una (.ipynb) dönüştürür.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "ddpm_colab.py")
OUT = os.path.join(HERE, "DDPM_CIFAR10_Colab.ipynb")

with open(SRC, encoding="utf-8") as f:
    lines = f.read().splitlines()

# Kaynağı # %% işaretlerine göre hücrelere böl
cells = []
cur = None
for line in lines:
    if line.startswith("# %%"):
        if cur is not None:
            cells.append(cur)
        label = line.replace("# %%", "").strip()
        cur = {"label": label, "lines": [f"# ===== {label} ====="]}
    elif cur is not None:
        cur["lines"].append(line)
cells.append(cur)

# Colab'da train() doğrudan çalışsın (__name__ koruması notebook'ta gereksiz)
for cell in cells:
    if cell["label"] == "[8] Eğitimi Başlat":
        cell["lines"] = ["# ===== [8] Eğitimi Başlat =====", "train()"]

nb_cells = []

# Başlık + talimatlar (markdown)
nb_cells.append({
    "cell_type": "markdown",
    "metadata": {},
    "source": [
        "# DDPM Mini Deneyi - CIFAR-10\n",
        "**Makale:** Ho, Jain, Abbeel (2020) *Denoising Diffusion Probabilistic Models*\n",
        "\n",
        "**Adımlar:**\n",
        "1. `Runtime > Change runtime type` menüsünden **T4 GPU** seçin.\n",
        "2. `Runtime > Run all` ile tüm hücreleri çalıştırın (veya hücreleri sırayla Shift+Enter).\n",
        "3. CIFAR-10 indirilir (~170 MB), sonra eğitim başlar. Eğitim **~1-1.5 saat** sürer. **Sekme açık kalsın** (kapalı sekmede Colab bağlantıyı keser).\n",
        "4. Eğitim biterken son hücre sonuçları **ddpm_results.zip** olarak indirir.\n",
        "5. Zip'teki PNG'leri ve loss.csv'yi Qoder sohbetine ekleyin.\n",
        "\n",
        "*Not: Eğitim kesintiye uğrarsa panik yok - son hücreyi tekrar çalıştırın, checkpoint'ten devam eder.*",
    ],
})

for cell in cells:
    nb_cells.append({
        "cell_type": "code",
        "metadata": {},
        "execution_count": None,
        "outputs": [],
        "source": [l + "\n" for l in cell["lines"]],
    })

# Sonuç indirme hücresi
nb_cells.append({
    "cell_type": "markdown",
    "metadata": {},
    "source": ["## Sonuçları İndir\n", "Aşağıdaki hücre zip'i indirir. İndirilen dosyaları Qoder'a ekleyin."],
})
nb_cells.append({
    "cell_type": "code",
    "metadata": {},
    "execution_count": None,
    "outputs": [],
    "source": [
        "import os, zipfile\n",
        "from google.colab import files\n",
        "\n",
        "zip_path = '/content/ddpm_results.zip'\n",
        "with zipfile.ZipFile(zip_path, 'w') as z:\n",
        "    for f in sorted(os.listdir('/content/ddpm_results')):\n",
        "        if f.endswith(('.png', '.csv')):\n",
        "            z.write(os.path.join('/content/ddpm_results', f), f)\n",
        "files.download(zip_path)\n",
    ],
})

nb = {
    "cells": nb_cells,
    "metadata": {
        "colab": {"provenance": []},
        "kernelspec": {"display_name": "Python 3", "name": "python3"},
        "language_info": {"name": "python"},
    },
    "nbformat": 4,
    "nbformat_minor": 0,
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(nb, f, ensure_ascii=False, indent=1)
print("Notebook yazıldı:", OUT, "| hücre sayısı:", len(nb_cells))
