Derin Öğrenmenin Matematiksel Temelleri — Proje Raporu

# Denoising Diffusion Probabilistic Models

Makale İncelemesi ve CIFAR-10 Deney Raporu

**Yazar** Helin Yanılmaz

**Referans Makale** Ho, Jain & Abbeel — NeurIPS 2020

**arXiv** 2006.11239

Özet

Bu rapor, Ho ve arkadaşlarının 2020 yılında NeurIPS'te sunduğu "Denoising Diffusion Probabilistic Models" (DDPM) makalesini incelemekte ve makalede tanımlanan yöntemi CIFAR-10 veri seti üzerinde uygulayan bir mini deneyin analizini sunmaktadır. Raporun ilk bölümleri makalenin motivasyonunu, ileri ve ters difüzyon süreçlerinin matematiksel temelini ve Lsimple kayıp fonksiyonunun önemini ele almaktadır. Sonraki bölümde gerçekleştirilen implementasyonun makale ile uyuşan ve ayrışan yönleri hiperparametre ve mimari düzeyinde karşılaştırılmaktadır. Deney çıktıları ve açık araştırma soruları raporun son bölümlerinde sunulmaktadır.

*Anahtar Kelimeler —* difüzyon modelleri, üretken modeller, derin öğrenme, U-Net, gürültü giderme, görüntü sentezi.

## I. Giriş

Üretken modeller, verinin temel olasılık dağılımını öğrenerek yeni ve gerçekçi örnekler sentezlemeyi amaçlar. Bu alanda Üretici Çekişmeli Ağlar (GAN) \[1\], Değişimsel Öz-Kodlayıcılar (VAE) \[2\] ve normalleştirici akışlar \[3\] uzun süre ön planda olmuştur. Ancak GAN'ların eğitim kararsızlığı ve mod çöküşü sorunu, VAE'lerin üretime yönelik bulanıklık problemi ile akış modellerinin mimari kısıtları, araştırmacıları alternatif yaklaşımlara yöneltmiştir.

Difüzyon olasılıksal modelleri bu boşluğu, termodinamik ilhamıyla tasarlanmış adımlı bir bozunma-onarım çerçevesiyle doldurmaktadır. Ho ve ark. \[4\], bu modellerin gürültü giderme skoru eşleştirme \[5\] ile bağlantısını kurarak sade ve etkili bir eğitim hedefi türetmiş; CIFAR-10 veri setinde FID 3.17 ile o dönemde koşulsuz görüntü üretiminde en iyi sonucu elde etmiştir.

Bu raporda söz konusu makale incelenmekte, temel matematiksel yapı açıklanmakta ve makalenin yöntemi CIFAR-10 üzerinde uygulayan bir mini deney sunulmaktadır. Deney, orijinal çalışmaya sadık kalmakla birlikte hesaplama kısıtları nedeniyle bazı basitleştirmeler içermektedir.

## II. İlgili Çalışmalar

Üretici modelleme tarihsel olarak dört ana çizgide ilerlemiştir. Goodfellow ve ark. \[1\] tarafından önerilen GAN'lar, üretici ve ayırt edici iki ağın çekişmeli eğitimine dayanır; yüksek görsel kalite sunar ancak mode collapse ve eğitim kararsızlığı sorunlarını beraberinde getirir. Kingma ve Welling'in \[2\] VAE modeli görece kararlı bir eğitim çerçevesi sunar; fakat Gauss önsel dağılımının getirdiği kısıt bulanık üretim örneklerine yol açar. Akış modelleri tam log-olabilirlik hesabına izin verir, buna karşılık geri dönüşümlü katman zorunluluğu mimari esnekliği kısıtlar.

Difüzyon modellerinin kökeni, Sohl-Dickstein vd. \[8\] tarafından önerilen denge-dışı termodinamik yaklaşımına dayanmaktadır. Bu çalışmada veri küçük adımlarla gürültüye dönüştürülür ve geri süreç bir sinir ağıyla öğrenilir; ancak model yüksek çözünürlüklü görüntülere ölçeklenememiş ve uzun süre sınırlı ilgi görmüştür. Song ve Ermon \[5\], veri dağılımının skor fonksiyonunu tahmin eden ve Langevin dinamikleri ile örnekleyen Noise Conditional Score Networks (NCSN) yöntemini paralel bir çizgide geliştirmiş; bu yaklaşım DDPM ile güçlü bir matematiksel ilişkiye sahiptir.

DDPM \[4\], difüzyon modellerinin eğitim hedefi ile denoising score matching arasındaki bağlantıyı kurarak ağırlıklı varyasyonel alt sınırı basit bir gürültü tahmini regresyonuna indirger. U-Net mimarisi \[9\], sinüzoidal zaman gömmeleri ve ağırlık üstel hareketli ortalaması (EMA) gibi pratik tekniklerle CIFAR-10 üzerinde FID 3.17 ve IS 9.46 değerlerine ulaşmıştır. Sonraki çalışmalar bu temeli Latent Diffusion Models ve DDIM \[7\] gibi örnekleme hızlandırma yöntemleriyle genişletmiştir.

## III. Makale Amacı

DDPM makalesinin temel amacı, difüzyon olasılıksal modelleri için yüksek kaliteli görüntü üretimine olanak tanıyan bir eğitim çerçevesi ortaya koymaktır. Makalenin iki ana bilimsel katkısı bulunmaktadır.

Birincisi, difüzyon modellerinin eğitiminde kullanılan değişimsel alt sınırın, gürültü giderme skoru eşleştirme ve Langevin dinamikleriyle matematiksel bağlantısının kurulmasıdır. Bu bağlantı, karmaşık olasılıksal bir hedefin uygulamada son derece sade bir karesel hata kaybına —*Lsimple*— indirgenmesini sağlamaktadır.

İkincisi, difüzyon modellerinin *aşamalı kayıplı sıkıştırma* olarak yorumlanabileceğinin gösterilmesidir; bu yorum modelleri otoregresif kodçözümün daha genel bir biçimi olarak konumlandırmaktadır. Sonuç olarak makale, GAN'lara rakip örnek kalitesini olabilirlik tabanlı ve kararlı bir eğitimle elde etmenin mümkün olduğunu kanıtlamaktadır.

## IV. Çözülen Problem

DDPM'in çözdüğü temel problem, önceki üretken modellerin üç ayrı kısıtını aynı anda giderme gerekliliğidir. GAN'lar yüksek görsel kalite sunmakla birlikte minimax oyununa dayalı kararsız eğitimleriyle bilinmektedir; ek olarak mod çöküşü, modelin veri dağılımının yalnızca dar bir bölümünü kapsamasına yol açmaktadır. VAE'ler görece kararlı eğitim sunar; ancak üretimde kullanılan Gauss önsel dağılımının getirdiği kısıt bulanık görüntülere neden olur. Normalleştirici akışlar tam olabilirliğe ulaşır fakat her katmanın geri dönüşümlü olma zorunluluğu mimari esnekliği kısıtlar.

Difüzyon modelleri bu sorunları farklı bir paradigmayla aşar: veri dağılımını doğrudan modellemeye çalışmak yerine *ileriye doğru* bir bozunma süreci tanımlanır ve model bu sürecin tersini öğrenir. İleri süreç sabit ve bilinen bir Markov zinciri olduğundan eğitim her zaman kararlıdır; ters sürecin adım adım işlemesi ise ince ayrıntıların kademeli olarak kazanılmasını sağladığından VAE'lerin bulanıklık sorununu ortadan kaldırır.

## V. Yöntem

### A. İleri Süreç

İleri süreç $q$, öğrenilen parametresi olmayan sabit bir Markov zinciridir. $\\beta_1, \\ldots, \\beta_T$ varyans programına göre her adımda görüntüye küçük bir Gauss gürültüsü eklenir. $\\alpha_t = 1-\\beta_t$ ve $\\bar{\\alpha}\_t = \\prod\_{s=1}^{t}\\alpha_s$ tanımlandığında herhangi bir $t$ anındaki gürültülü görüntü kapalı formda elde edilir:

$$q(\\mathbf{x}\_t \\mid \\mathbf{x}\_0) = \\mathcal{N}\\!\\left(\\sqrt{\\bar{\\alpha}\_t}\\,\\mathbf{x}\_0,\\;(1-\\bar{\\alpha}\_t)\\mathbf{I}\\right) \\tag{1}$$

Bu ifade eğitim sırasında her örnek için rasgele seçilen bir $t$ anındaki gürültülü görüntünün tek adımda hesaplanmasına olanak tanır; böylece bütün zincirin adım adım simüle edilmesi gerekmez.

### B. Ters Süreç ve Örnekleme

Ters süreç, $\\mathbf{x}\_T \\sim \\mathcal{N}(\\mathbf{0}, \\mathbf{I})$ saf gürültüsünden başlayarak her adımda $\\theta$ parametreli $\\varepsilon\_\\theta$ ağının tahmin ettiği gürültüyü çıkarır. Sabit arka-plan varyansı $\\tilde{\\beta}\_t = \\beta_t(1-\\bar{\\alpha}\_{t-1})/(1-\\bar{\\alpha}\_t)$ kullanılarak her adım şu biçimde tanımlanır:

$$\\mathbf{x}\_{t-1} = \\frac{1}{\\sqrt{\\alpha_t}}\\!\\left(\\mathbf{x}\_t - \\frac{\\beta_t}{\\sqrt{1-\\bar{\\alpha}\_t}}\\,\\varepsilon\_\\theta(\\mathbf{x}\_t,t)\\right) + \\sigma_t\\mathbf{z} \\tag{2}$$

$t=0$ adımında gürültü eklenmez ($\\mathbf{z}=\\mathbf{0}$). Örnekleme $T$ adım boyunca tekrarlanır; bu işlem hesaplama açısından maliyetlidir ancak kaliteli görüntüler üretir.

### C. $\\mathcal{L}\_\\text{simple}$ Kayıp Fonksiyonu

Makalenin en önemli pratik katkısı, karmaşık KL ıraksaması ifadelerinin ağırlıksız bir MSE hedefine indirgenmesidir. Ağ, $t$ anında eklenen $\\varepsilon$ gürültüsünü doğrudan tahmin eder:

$$\\mathcal{L}\_\\text{simple}(\\theta) = \\mathbb{E}\_{t,\\mathbf{x}\_0,\\varepsilon}\\!\\left\[\\left\\|\\varepsilon - \\varepsilon\_\\theta\\!\\left(\\sqrt{\\bar{\\alpha}\_t}\\,\\mathbf{x}\_0 + \\sqrt{1-\\bar{\\alpha}\_t}\\,\\varepsilon,\\;t\\right)\\right\\|^2\\right\] \\tag{3}$$

Küçük $t$ değerlerindeki terimlerin görece az ağırlıklandırılması modelin zor gürültü azaltma adımlarına odaklanmasını sağlar. Ablasyon çalışmasında $\\tilde{\\mu}$ tahmini yapan modelin FID 13.22 elde ettiği, $\\mathcal{L}\_\\text{simple}$ ile $\\varepsilon$ tahmini yapan modelin ise FID 3.17'ye ulaştığı görülmüştür.

## VI. Veri Seti

Orijinal makale CIFAR-10 (32×32 RGB, 60.000 örnek) veri setini temel kıyaslama olarak kullanmış; LSUN Bedroom, LSUN Cat, LSUN Church ve CelebA-HQ (tümü 256×256 RGB) veri setleriyle de deneyler gerçekleştirmiştir. CIFAR-10 eğitimi 800.000 adım ve Google TPU v3-8 ile tamamlanmıştır.

Bu çalışmada makalenin orijinal veri seti olan CIFAR-10 kullanılmıştır. 32×32 RGB, 50.000 eğitim görüntüsünden oluşan bu veri seti 10 kategoriyi (uçak, otomobil, kuş, kedi, geyik, köpek, kurbağa, at, gemi, kamyon) kapsar. Model 1,32 milyon parametreye sahip olup her epoch yaklaşık 390 mini-batch içermektedir. Deney 50 epoch (yaklaşık 19.500 adım) ve Google Colab T4 GPU ile yürütülmüştür.

## VII. Implementasyon Karşılaştırması

Implementasyon, matematiksel çekirdek açısından makaleye büyük ölçüde sadık kalmaktadır. Aşağıdaki tablolar hiperparametreleri ve mimari kararları özetlemektedir.

Tablo 1 — Hiperparametre Karşılaştırması

| Parametre | Makale (Ho vd. 2020) | Bu Çalışma |
| --- | --- | --- |
| β1 / βT | 10⁻⁴ / 0.02 | 10⁻⁴ / 0.02 ✓ |
| β programı | Doğrusal | Doğrusal ✓ |
| Öğrenme oranı | 2×10⁻⁴ | 2×10⁻⁴ ✓ |
| Batch boyutu | 128 | 128 ✓ |
| Dropout | 0.1 | 0.1 ✓ |
| EMA decay | 0.9999 | 0.999 ⚠ |
| T (difüzyon adımı) | 1000 | 300 ⚠ |
| Eğitim adımı | 800k | \~19.5k ⚠ |

Tablo 2 — Mimari Karşılaştırma

| Özellik | Makale | Bu Çalışma |
| --- | --- | --- |
| Group Norm | ✓ | ✓ |
| Residual blok | ✓ | ✓ |
| Skip bağlantısı (U-Net) | ✓ | ✓ |
| Zaman koşullandırma | ✓ her blok | ✓ her blok |
| Self-attention | ✓ 16×16 | Yok ⚠ |
| Veri artırma | ✓ yatay çevirme | Yok ⚠ |

İleri süreç (Denklem 1), ters adım (Denklem 2) ve $\\mathcal{L}\_\\text{simple}$ (Denklem 3) birebir uygulanmıştır. $T=1000$ yerine $T=300$ kullanılması kasıtlı bir basitleştirmedir. EMA decay 0.999, makale değeri olan 0.9999'dan hafif düşük olsa da kısa eğitimlerde daha hızlı güncelleme sağlaması nedeniyle avantajlı olabilir. Self-attention bloğunun eksikliği küresel tutarlılığı etkileyebilir; makalede $16{\\times}16$ çözünürlükte kullanılan dikkat mekanizması bu implementasyonda yer almamaktadır.

## VIII. Deney Çıktıları ve Sonuçlar

Deney CIFAR-10 veri seti üzerinde 50 epoch, $T = 300$ difüzyon adımı ve Google Colab T4 GPU ile tamamlanmıştır. Makale aynı veri setinde 800k adım ve TPU v3-8 ile FID 3.17, IS 9.46 raporlamıştır; bu çalışmada eğitim süresi \~19.500 adımla sınırlı kalmış ve FID hesaplanmamıştır. Karşılaştırma dolayısıyla nitel düzeyde kalmaktadır.

### A. Kayıp Eğrisi

$\\mathcal{L}\_\\text{simple}$ kaybı ilk epoch'ta 0.2208'den başlamış ve 50. epoch sonunda 0.0611'e gerilemiştir; bu %72.3 oranında bir düşüşe karşılık gelmektedir. En sert iniş ilk 5 epoch'ta gerçekleşmiştir: kayıp 0.0779'a düşmüş, yani toplam düşüşün yaklaşık %89'u yalnızca bu sürede tamamlanmıştır. 25–30. epoch civarında eğri platoya ulaşmış; son 20 epoch boyunca kayıp 0.062–0.061 aralığında kararlı seyretmiştir. Aşırı öğrenme belirtisi gözlemlenmemiş olup bu davranış $\\mathcal{L}\_\\text{simple}$'ın sade MSE formülasyonunun kararlı bir optimizasyon yüzeyi oluşturduğunu doğrulamaktadır.

![Kayıp eğrisi](/_blob/47471eb23f3e606f61504376cd6df5fe)

**Şekil 1.** DDPM eğitim kayıp eğrisi — CIFAR-10, 50 epoch. Epoch 1: 0.2208 → Epoch 50: 0.0611 (%72.3 azalma).

### B. Üretilen Görüntüler

64 RGB görüntüden oluşan örnekleme ızgarası, modelin CIFAR-10 kategorilerini başarıyla öğrendiğini ortaya koymaktadır. Hayvan kategorilerinden köpek, kedi, at, geyik ve kuş siluetleri ile araç kategorilerinden otomobil ve kamyon formları tanınabilir düzeydedir. Nicel olarak üretilen örneklerin piksel ortalaması 0.467 (gerçek CIFAR-10: 0.472) ve standart sapması 0.257 (gerçek: 0.253) olarak ölçülmüştür; kanal bazlı ortalamalar R=0.477, G=0.473, B=0.451 olup gerçek verideki R > G > B sıralamasını korumaktadır. Kenar belirginliği göstergesi olarak kullanılan Laplacian varyansı, üretilen örneklerde gerçek verinin %81'i düzeyindedir. Çeşitlilik açısından 64 örnek arasında en yakın çiftin piksel uzaklığı 32.5, medyan uzaklık ise 65.4 olarak ölçülmüş; mode collapse'a işaret eden tekrarlayan kalıplara rastlanmamıştır.

![64 üretilen görüntü ızgarası](/_blob/0fa146be9318753fc73dfb6afc06d33e)

**Şekil 2.** 50. epoch sonunda üretilen 64 CIFAR-10 görüntüsü (8×8 ızgara). Piksel ort. 0.467, std 0.257.

### C. Aşamalı Gürültü Azaltma

Yedi kareden oluşan görselleştirme ters sürecin işleyişini açıkça ortaya koymaktadır. İlk beş kare yüksek varyanslı renkli piksel gürültüsü içermekte; bu durum CIFAR-10'un üç kanallı yapısından kaynaklanmaktadır. Altıncı karede nesne formunun ana hatları ve renk bölgeleri belirginleşmekte; son karede ise yapısal bir nesne ortaya çıkmaktadır. Nicel olarak piksel standart sapması ters süreç boyunca 0.376'dan 0.216'ya düzenli biçimde azalmakta; bu da görüntünün önce genel kompozisyon düzeyinde belirginleştiğini, ince ayrıntıların ise son adımlarda yerleştiğini göstermektedir. Bu gözlem, makalenin ters süreci "aşamalı kayıplı çözme" (progressive lossy decompression) olarak yorumlamasıyla tutarlıdır.

![Aşamalı gürültü azaltma](/_blob/78652f4c5d11deeff14d13b14d57465d)

**Şekil 3.** Ters difüzyon süreci: xT (saf gürültü) → x0 (üretilen görüntü), 7 ara adım. Piksel std: 0.376 → 0.216.

### D. Gizli Uzay İnterpolasyonu

Sekiz görüntüden oluşan interpolasyon şeridi, iki rasgele gürültü vektörü arasındaki doğrusal geçişi göstermektedir. Şeridin iki ucunda farklı hayvan sahneleri yer almakta; geçiş boyunca ara görüntüler anlamsız piksel karışımı yerine tanınabilir doğa ortamı ve hayvan formu içermektedir. Ardışık kareler arasındaki piksel farkları düzenli ve aynı büyüklük mertebesindedir (0.09–0.15 aralığı); zincirin iki ucundaki görüntüler ise birbirinden belirgin şekilde farklıdır. Geçişlerde ani sıçrama görülmemesi, öğrenilen gürültü uzayının sürekli ve bağlantılı olduğuna işaret eder. Ancak sınıf etiketiyle koşullandırma yapılmadığından kategoriler arası geçişlerde belirsizlik beklenen bir durumdur.

![Gizli uzay interpolasyonu](/_blob/6f933085f398d8b4fbec03dedc884dd1)

**Şekil 4.** İki gürültü vektörü arasında doğrusal gizli uzay interpolasyonu (8 adım). Ardışık farklar: 0.09–0.15.

## IX. Açık Sorular ve Tartışma

**T adım sayısının etkisi.** $T = 300$ ile $T = 1000$ arasındaki fark, her ters adımda yapılan "atlama" büyüklüğünü etkiler. Görüntünün ince dokusundaki kayıp nicel olarak nasıl ölçülmelidir?

**Self-attention ve küresel tutarlılık.** Makale attention'ı 16×16 çözünürlükte kullanmaktadır. Bu implementasyonda dikkat mekanizması eksik olduğundan küresel nesne tutarlılığı sınırlı kalmıştır; eklenmesi üretim kalitesini belirgin şekilde artırır mı?

**$\\mathcal{L}\_\\text{simple}$ ve log-likelihood çelişkisi.** $\\mathcal{L}\_\\text{simple}$, gerçek sınırdan daha iyi FID sunarken daha kötü NLL vermektedir. Küçük-$t$ terimlerinin ağırlıksız bırakılması örnekleme kalitesini neden artırırken sıkıştırma başarımını düşürmektedir?

**Koşullu üretim.** CIFAR-10 sınıf etiketleriyle koşullandırılmış bir DDPM belirli nesne kategorilerini hedefleyerek üretim yapabilir mi? Classifier-free guidance \[6\] bu probleme nasıl uygulanır?

**Örnekleme hızlandırma.** $T$ ters adımın tamamı her örnekte çalışmak zorunda mıdır? DDIM \[7\] deterministik yollarla bu maliyeti nasıl düşürür ve kalite kaybı ne olur?

## X. Sonuç

Bu rapor, DDPM'in matematiksel temelini, çözdüğü problemi ve anahtar tasarım kararlarını incelemiş; ardından bu kararların CIFAR-10 üzerindeki bir mini deneyle karşılaştırmasını sunmuştur. İmplementasyonun matematiksel çekirdeği (ileri süreç, ters adım, $\\mathcal{L}\_\\text{simple}$) makaleye birebir sadık kalmaktadır. $T=300$, self-attention eksikliği ve kısa eğitim süresi (\~19.5k adım) başlıca ayrışma noktalarıdır. Kayıp %72.3 azalmış ve üretilen RGB görüntülerde CIFAR-10 kategorileri nitel olarak tanınabilir düzeye ulaşmıştır. Makaleyle nicel karşılaştırma için FID hesaplaması ve tam ölçekli eğitim gerekmektedir.

## Referanslar

1. I. Goodfellow ve ark., "Generative Adversarial Nets," NeurIPS, 2014.
2. D. P. Kingma ve M. Welling, "Auto-Encoding Variational Bayes," ICLR, 2014.
3. D. Rezende ve S. Mohamed, "Variational Inference with Normalizing Flows," ICML, 2015.
4. J. Ho, A. Jain ve P. Abbeel, "Denoising Diffusion Probabilistic Models," NeurIPS, 2020.
5. Y. Song ve S. Ermon, "Generative Modeling by Estimating Gradients of the Data Distribution," NeurIPS, 2019.
6. J. Ho ve T. Salimans, "Classifier-Free Diffusion Guidance," NeurIPS Workshop, 2021.
7. J. Song, C. Meng ve S. Ermon, "Denoising Diffusion Implicit Models," ICLR, 2021.
8. J. Sohl-Dickstein, E. Weiss, N. Maheswaranathan ve S. Ganguli, "Deep Unsupervised Learning using Nonequilibrium Thermodynamics," ICML, 2015.
9. O. Ronneberger, P. Fischer ve T. Brox, "U-Net: Convolutional Networks for Biomedical Image Segmentation," MICCAI, 2015.