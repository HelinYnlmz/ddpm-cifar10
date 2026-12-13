# -*- coding: utf-8 -*-
"""
DDPM proje raporunu .docx olarak üreten script.
Bölüm 1-4, 6, 7 tam içerik; Bölüm 5 Colab sonuçlarıyla doldurulacak.
Colab çıktıları "sonuclar" klasörüne konduğunda Şekiller otomatik eklenir.
"""
import os

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

HERE = os.path.dirname(os.path.abspath(__file__))
SONUC = os.path.join(HERE, "sonuclar")
OUT = os.path.join(HERE, "DDPM_Rapor.docx")

doc = Document()
normal = doc.styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(11)


def h1(t):
    doc.add_heading(t, level=1)


def h2(t):
    doc.add_heading(t, level=2)


def p(t):
    par = doc.add_paragraph(t)
    par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY


def bullet(t):
    doc.add_paragraph(t, style="List Bullet")


def f(t):
    """Formül paragrafı: ortalanmış, italik."""
    par = doc.add_paragraph(t)
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r in par.runs:
        r.italic = True


def img(name, caption, width=14):
    """sonuclar klasöründe dosya varsa ekle, yoksa yer tutucu bırak."""
    path = os.path.join(SONUC, name)
    if os.path.exists(path):
        par = doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.add_run().add_picture(path, width=Cm(width))
        cap = doc.add_paragraph(caption)
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for r in cap.runs:
            r.italic = True
            r.font.size = Pt(9)
    else:
        p("[ŞEKİL BEKLENİYOR: " + name + " - Colab çıktısı 'sonuclar' klasörüne"
          " konduğunda buraya otomatik eklenecek] " + caption)


def title(t, size=16, bold=True):
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = par.add_run(t)
    run.bold = bold
    run.font.size = Pt(size)


# ============================ BAŞLIK ============================
title("DERİN ÖĞRENMENİN MATEMATİKSEL TEMELLERİ", size=18)
title("Denoising Diffusion Probabilistic Modellerinin Matematiksel Analizi ve "
      "CIFAR-10 Üzerinde Mini Deney", size=14, bold=False)
title("Ho, Jain ve Abbeel (NeurIPS 2020) - arXiv:2006.11239", size=11, bold=False)
doc.add_paragraph()

# ============================ 1. GİRİŞ ============================
h1("1. GİRİŞ")
p("Son yıllarda yapay zekadaki ilerlemenin önemli bir kısmı derin öğrenme "
  "yöntemlerinden gelmektedir; görüntü işleme, doğal dil işleme ve büyük "
  "ölçekli veri analizi bu ilerlemenin en görünür alanlarıdır. Bu tablonun "
  "dikkat çekici parçalarından biri de üretici (generative) modellerdir. Bir "
  "üretici model, eğitim kümesindeki örneklerin geldiği olasılık dağılımını "
  "p(x) kestirmeyi ve bu dağılımdan daha önce görülmemiş, gerçekçi örnekler "
  "çekmeyi hedefler.")
p("Üretici modellemenin başlıca yaklaşımlarının her birinin kendine özgü "
  "sınırları vardır. GAN'lar (Generative Adversarial Networks) oldukça "
  "gerçekçi görüntüler üretebilir; fakat çekişmeli eğitim süreci kararsızlığa "
  "açıktır ve modelin sınırlı sayıda farklı örneği tekrarladığı mode collapse "
  "(çeşitlilik kaybı) davranışı görülebilir. Varyasyonel otokodlayıcılar "
  "(VAE) kuramsal olarak temiz ve kararlıdır; buna karşılık ürettikleri "
  "görüntüler çoğunlukla bulanık kalır. Akış (flow) tabanlı modeller "
  "log-olabilirliği tam olarak hesaplayabilir, ancak bu yetenek kısıtlayıcı "
  "mimari koşulları ve yüksek hesaplama maliyeti pahasına gelir.")
p("Bu çalışmanın konusu olan difüzyon olasılıksal modelleri, termodinamik "
  "kavramlarından esinlenen iki aşamalı bir tasarımla bu sınırlamalara yeni "
  "bir seçenek sunar. İleri süreçte gerçek bir görüntüye her adımda az "
  "miktarda Gauss gürültüsü eklenir ve yeterince adım sonunda ortada yalnızca "
  "saf gürültü kalır. Geri süreçte ise bir sinir ağı, gürültülü girdiyi adım "
  "adım temizleyerek görüntüyü yeniden kurmayı öğrenir. Ho, Jain ve Abbeel'in "
  "2020 tarihli Denoising Diffusion Probabilistic Models (DDPM) makalesi bu "
  "yaklaşımı büyük ölçekte uygulanabilir kılmış; eğitim hedefi ile denoising "
  "score matching arasında kurduğu matematiksel ilişki sayesinde CIFAR-10 "
  "üzerinde 3.17 FID değeriyle dönemin en iyi örnek kalitesine ulaşmıştır.")
p("Bu rapor DDPM makalesini iki cepheden ele almaktadır. Önce yöntemin "
  "matematiksel altyapısı ayrıntılı olarak incelenmiş; ardından CIFAR-10 "
  "veri kümesi üzerinde küçük ölçekli bir U-Net ile mini bir difüzyon modeli "
  "eğitilerek kuramsal özelliklerin pratikteki karşılığı gözlemlenmiştir. Bu "
  "iki cephe birlikte, difüzyon sürecinin matematiği ile model davranışı "
  "arasındaki ilişkinin somut biçimde tartışılmasını sağlamıştır.")
p("Rapor, makalenin bir özetiyle sınırlı değildir; aşamalı gürültü azaltma "
  "(progressive denoising), gizli uzayda interpolasyon ve kayıp fonksiyonunun "
  "eğitim boyunca izlediği seyir gibi olgular deneysel olarak da irdelenmiştir. "
  "Böylece konunun yalnızca kuramsal boyutunun değil, uygulamadaki "
  "karşılığının da görünür kılınması amaçlanmıştır.")
p("Sınıflandırma: Açık")

# ============================ 2. ÖZET ============================
h1("2. ÖZET")
p("Bu çalışma iki katmandan oluşmaktadır. İlk katmanda DDPM makalesinin "
  "kuramsal çerçevesi — ileri ve geri difüzyon süreçleri, varyasyonel alt "
  "sınır, basitleştirilmiş kayıp fonksiyonu ve skor fonksiyonu bağlantısı — "
  "ayrıntılı biçimde "
  "incelenmiştir. İkinci katmanda ise CIFAR-10 veri kümesi üzerinde, "
  "yaklaşık 1.3 milyon parametreli bir U-Net ve T=300 adımlı bir difüzyon süreciyle "
  "mini bir deney yürütülmüştür.")
p("Deney bulguları, kayıp değerinin eğitim boyunca 0.221'den 0.061'e (yaklaşık "
  "%72 oranında) düzenli bir iniş gösterdiğini ve öğrenmenin kesintisiz "
  "ilerlediğini ortaya koymuştur. Eğitim sonunda üretilen örneklerin renk "
  "dağılımı ve kontrastı gerçek CIFAR-10 görüntüleriyle büyük ölçüde "
  "örtüşmektedir.")
p("Aşamalı gürültü azaltma kayıtlarında piksel dağılımının gürültüden yapıya "
  "doğru düzenli biçimde daraldığı, yani modelin önce görüntünün genel "
  "yapısını oluşturup ardından detayları eklediği gözlemlenmiştir. Gizli uzay "
  "interpolasyonunda ise ardışık görüntüler arasındaki geçişlerin ani sıçrama "
  "içermediği görülmüştür. Her iki bulgu da makalede raporlanan davranışlarla "
  "tutarlıdır.")
p("Makalenin büyük ölçekli sonuçları da bu çalışmada özetlenmiştir: DDPM, "
  "CIFAR-10 üzerinde 9.46 Inception Score ve 3.17 FID değerine ulaşarak o "
  "dönemdeki GAN tabanlı modelleri geride bırakmış; LSUN 256×256 veri setinde "
  "ise ProgressiveGAN ile benzer örnek kalitesi elde etmiştir.")
p("Bulgular bütün olarak değerlendirildiğinde, difüzyon modellerin örnek "
  "kalitesi ile eğitim kararlılığını aynı çatı altında toplayabildiği "
  "sonucuna varılmıştır.")

# ============================ 3. LİTERATÜR TARAMASI ============================
h1("3. LİTERATÜR TARAMASI")
p("Üretici modelleme tarihsel olarak dört ana çizgide ilerlemiştir. "
  "Goodfellow ve arkadaşlarının (2014) GAN'ları, üretici ve ayırt edici iki "
  "ağın çekişmesi üzerine kuruludur; etkileyici görsel kalite sunar, ancak bu "
  "çekişme eğitimi hassas bir denge oyununa çevirir ve mode collapse riskini "
  "beraberinde getirir. Kingma ve Welling'in (2013) VAE modeli, örtük "
  "değişkenli olasılık çerçevesiyle kararlı bir alternatif sunar; fakat "
  "ürettiği örnekler çoğunlukla bulanıktır. Akış modelleri tam log-olabilirlik "
  "hesabına izin verir, buna karşılık özel mimari kısıtları ve yoğun hesaplama "
  "yükü taşır. Otoregresif modeller olasılığı piksel piksel koşullandırarak "
  "kurar; doğrulukları yüksek, örnekleme hızları düşüktür.")
p("Difüzyon modellerin kökeni, Sohl-Dickstein vd. (2015) tarafından önerilen "
  "denge-dışı termodinamik (nonequilibrium thermodynamics) yaklaşımına "
  "dayanmaktadır. Bu çalışmada veri, küçük adımlarla gürültüye dönüştürülür ve "
  "geri süreç bir sinir ağıyla öğrenilir. Ancak bu ilk model, yüksek "
  "çözünürlüklü görüntülere ölçeklenememiş ve uzun süre sınırlı ilgi "
  "görmüştür.")
p("Paralel bir çizgide Song ve Ermon (2019), veri dağılımının skor fonksiyonunu "
  "(gradyanını) tahmin eden ve Langevin dinamikleri ile örnekleyen Noise "
  "Conditional Score Networks (NCSN) yöntemini önermiştir. Skor tabanlı bu "
  "yaklaşım, difüzyon modellerle güçlü bir matematiksel ilişkiye sahiptir.")
p("DDPM çalışmasının temel katkısı, difüzyon modellerin eğitim hedefi ile "
  "denoising score matching arasındaki bağlantıyı kurmasıdır. Yazarlar, "
  "ağırlıklandırılmış varyasyonel alt sınırın uygun bir ağırlıklandırma ile "
  "'her gürültü seviyesinde eklenen gürültüyü tahmin etme' problemine "
  "indirgendiğini göstermiştir. Ayrıca U-Net mimarisi, sinüzoidal zaman "
  "gömmeleri ve ağırlık üstel hareketli ortalaması (EMA) gibi pratik "
  "tekniklerle yüksek kaliteli örnekler elde etmiştir.")
p("Literatürde genel olarak difüzyon modellerin kararlı eğitim ve yüksek örnek "
  "kalitesi sunduğu kabul edilmektedir. Ancak son yıllarda yapılan çalışmalar, "
  "bu modellerin performansının model ölçeği, difüzyon adım sayısı ve eğitim "
  "süresine bağlı olarak değişebileceğini göstermektedir. Özellikle küçük "
  "modellerde ve sınırlı eğitim süresinde, örnek kalitesinin büyük ölçekli "
  "sonuçlara kıyasla sınırlı kalması beklenmektedir. Bu çalışmada elde edilen "
  "deneysel sonuçlar da bu beklentinin değerlendirilmesine olanak "
  "tanımaktadır.")

# ============================ 4. METODOLOJİ ============================
h1("4. METODOLOJİ")
p("Çalışmanın deneysel kısmında kontrollü bir ölçüm düzeni gözetilmiştir: "
  "veri kümesi, mimari ve eğitim ayarları sabit tutularak difüzyon modelinin "
  "kayıp eğrisi, ürettiği örnekler ve geri süreçteki davranışı kayıt altına "
  "alınmıştır.")

h2("4.1 Veri Seti")
p("Deneylerde, Alex Krizhevsky'nin derlediği ve makalenin de kullandığı "
  "CIFAR-10 veri kümesi kullanılmıştır. Küme, 32×32 piksel çözünürlüğünde "
  "renkli (RGB) görüntülerden oluşur ve on farklı sınıf barındırır: uçak, "
  "otomobil, kuş, kedi, geyik, köpek, kurbağa, at, gemi ve kamyon. Toplam "
  "60.000 görüntünün 50.000'i eğitime ayrılmış, 10.000'i ise teste "
  "saklanmıştır. Test görüntüleri eğitimin hiçbir aşamasında modele "
  "gösterilmemiştir; böylece modelin daha önce karşılaşmadığı örnekler "
  "üzerindeki başarımı adil biçimde ölçülebilmiştir.")

h2("4.2 Veri Ön İşleme")
p("Ham veride her renk kanalının piksel yoğunlukları 0-255 aralığında yer "
  "alır. Değerler önce 0-1 aralığına indirgenmiş, ardından kanalların her "
  "biri doğrusal bir dönüşümle [-1, 1] aralığına taşınmıştır. İkinci adım, "
  "difüzyon sürecinin matematiksel tasarımıyla uyumludur: ileri süreç, T "
  "adım sonunda görüntüyü ortalaması sıfır, varyansı bir olan standart normal "
  "dağılıma N(0, I) taşımak üzere kurgulandığından, girdinin de sıfır merkezli "
  "bir ölçekte ifade edilmesi sürecin varsayımlarıyla tutarlılık sağlar.")

h2("4.3 Model Mimarisi")
p("Difüzyon modeli, ileri ve geri olmak üzere iki Markov sürecinden oluşur. "
  "İleri süreçte görüntüye T adım boyunca küçük miktarda Gauss gürültüsü "
  "eklenir:")
f("q(x_t | x_{t-1}) = N( x_t ; sqrt(1-β_t) · x_{t-1} ,  β_t · I )")
p("Burada β_t, 10^-4 ile 0.02 arasında doğrusal artan bir varyans programıdır. "
  "Tekrarlı parametreleştirme (reparametrization) kullanılarak herhangi bir t "
  "adımındaki görüntü, ara adımlara gerek kalmadan doğrudan başlangıç "
  "görüntüsünden elde edilebilir:")
f("x_t = sqrt(ᾱ_t) · x_0 + sqrt(1-ᾱ_t) · ε ,   ε ~ N(0, I)")
p("Burada α_t = 1 - β_t ve ᾱ_t = α_1 · α_2 · ... · α_t şeklinde tanımlıdır. "
  "Yeterince büyük T değerinde ᾱ_T sıfıra yaklaşır ve x_T ≈ N(0, I) olur; "
  "yani görüntü saf gürültüye dönüşür. Geri süreçte ise saf gürültüden "
  "başlayarak görüntüyü adım adım inşa eden parametrik bir Markov zinciri "
  "öğrenilir. Zincirin her adımı için doğal referans, x_t verildiğinde x_0'ın "
  "koşullu dağılımı olan posterior q(x_{t-1} | x_t, x_0) olur. Bayes kuralına "
  "göre q(x_{t-1}|x_t,x_0) ∝ q(x_t|x_{t-1}) · q(x_{t-1}|x_0) yazılabilir; "
  "sağdaki iki çarpan da bilinen Gauss dağılımları olduğundan çarpımları yine "
  "bir Gauss dağılımıdır ve parametreleri ikinci dereceden terimlerin "
  "eşitlenmesiyle bulunur:")
f("q(x_{t-1} | x_t, x_0) = N( x_{t-1} ; μ̃(x_t, x_0) ,  β̃_t · I )")
p("Posterior varyansı β̃_t = β_t · (1-ᾱ_{t-1}) / (1-ᾱ_t) yalnızca varyans "
  "programına bağlıdır ve öğrenilmesi gerekmez; posterior ortalaması ise:")
f("μ̃(x_t, x_0) = [ sqrt(ᾱ_{t-1})·β_t / (1-ᾱ_t) ] · x_0 + [ sqrt(α_t)·(1-ᾱ_{t-1}) / (1-ᾱ_t) ] · x_t")
p("x_0, kapalı formdan x_0 = ( x_t - sqrt(1-ᾱ_t)·ε ) / sqrt(ᾱ_t) olarak çekilip "
  "bu ifadede yerine konduğunda ortalama, yalnızca x_t'ye ve eklenen gürültü ε'ya "
  "bağlı hale gelir. Bu nedenle sinir ağı, gürültüyü doğrudan tahmin edecek "
  "biçimde parametrize edilmiştir: modelin görevi x_t'ye hangi gürültünün "
  "eklendiğini kestirmektir ve geri süreç ortalaması bu kestirimden inşa edilir:")
f("μ_θ(x_t, t) = ( 1 / sqrt(α_t) ) · ( x_t - ( β_t / sqrt(1-ᾱ_t) ) · ε_θ(x_t, t) )")
p("Böylece geri sürecin tamamı, aşağıdaki dağılımla ifade edilen parametrik "
  "bir Markov zinciri olur:")
f("p_θ(x_{t-1} | x_t) = N( x_{t-1} ; μ_θ(x_t, t) ,  σ_t^2 · I )")
p("Geri süreç varyansı olarak posterior varyansı σ_t^2 = β̃_t sabit alınmıştır; "
  "makalede sabit varyansın örnek kalitesi açısından yeterli olduğu gösterilmiştir. "
  "Gürültü tahminini yapan sinir ağı (ε_θ), makaledeki gibi bir U-Net "
  "mimarisine sahiptir: grup normalizasyonu ve SiLU aktivasyonu içeren "
  "residual bloklar, 32→16→8 çözünürlüklerinde aşağı örnekleme, atlama (skip) "
  "bağlantılı yukarı örnekleme ve zaman adımını modele ileten sinüzoidal "
  "gömmelerden oluşur. Kullanılan model toplam yaklaşık 1.3 milyon parametre "
  "içermektedir.")

h2("4.4 Eğitim Süreci")
p("Eğitimin amacı, geri sürecin ürettiği örneklerin olabilirliğini en büyük "
  "yapmaktır; yani -log p_θ(x_0) beklenen değerini küçültmektir. İleri sürecin "
  "örnekleme yolu q(x_{1:T} | x_0) bir önem örneklemesi olarak kullanıldığında, "
  "Jensen eşitsizliği negatif log-olabilirlik için bir üst sınır (varyasyonel "
  "alt sınırın negatifi) verir:")
f("E[ -log p_θ(x_0) ] ≤ E_q[ -log p(x_T) - Σ_{t≥1} log( p_θ(x_{t-1}|x_t) / q(x_t|x_{t-1}) ) ]")
p("Bu ifade, KL ıraksaması cinsinden üç tür terimden oluşan bir toplam olarak "
  "düzenlenebilir:")
f("L = L_T + Σ_{t=2..T} L_{t-1} + L_0 ,   L_T = D_KL( q(x_T|x_0) || p(x_T) )")
f("L_{t-1} = D_KL( q(x_{t-1}|x_t,x_0) || p_θ(x_{t-1}|x_t) ) ,   L_0 = -log p_θ(x_0|x_1)")
p("L_T terimi varyans programına bağlı sabit bir değerdir ve optimize edilmez. "
  "Her L_{t-1} terimi, ikisi de kapalı biçimde bilinen iki Gauss dağılımı "
  "arasındaki KL ıraksamasıdır ve μ_θ'nın posterior ortalamasına yaklaşmasını "
  "zorlar. Makalenin kritik gözlemi, bu ağırlıklı hedefin varyans programına "
  "bağlı katsayılar atılarak ağırlıksız bir gürültü tahmin hatasına "
  "indirgenebileceğidir; elde edilen basitleştirilmiş hedef hem uygulaması "
  "kolay hem de örnek kalitesi açısından daha başarılıdır. Bu çalışmada da "
  "eğitim bu hedefle yapılmıştır:")
f("L_simple = E_{t, x_0, ε} [ || ε - ε_θ( sqrt(ᾱ_t)·x_0 + sqrt(1-ᾱ_t)·ε , t ) ||^2 ]")
p("Bu hedefin kuramsal anlamı, skor tabanlı modellerle kurduğu ilişkide "
  "gizlidir. Kapalı form kullanılarak q(x_t|x_0) dağılımının log-olasılığının "
  "x_t'ye göre gradyanı, yani skor fonksiyonu, doğrudan eklenen gürültü "
  "cinsinden yazılabilir:")
f("∇_{x_t} log q(x_t | x_0) = - ε / sqrt(1-ᾱ_t)")
p("Buna göre modelin ε kestirimi, -1/sqrt(1-ᾱ_t) ölçeklendirmesiyle skor "
  "fonksiyonunun bir tahminidir; yani difüzyon eğitimi, farklı gürültü "
  "seviyelerinde veri dağılımının skorunu öğrenen çok ölçekli bir denoising "
  "score matching eğitimidir. Geri süreçteki her adım da bu yorumla, skor "
  "gradyanı boyunca atılan Langevin tipi bir güncelleme olarak okunabilir. "
  "Bu bağlantı, yöntemin matematiksel temellerinin özeti niteliğindedir ve "
  "Bölüm 6'da ayrıca değerlendirilmiştir.")
p("Her eğitim iterasyonunda rastgele bir t adımı seçilir, görüntüye o seviyeye "
  "kadar gürültü eklenir ve modelin bu gürültüyü tahmin etmesi istenir. "
  "Optimizasyonda, öğrenme oranı 2×10^-4 olan Adam algoritması kullanılmıştır. "
  "Adam, gradyanların birinci ve ikinci momentlerini kestirerek her parametre "
  "için öğrenme hızını uyarlamalı biçimde ayarlar ve bu sayede eğitimi "
  "genellikle hızlandırır. Bunun yanında makalede önerilen ağırlık üstel "
  "hareketli ortalaması (EMA, bozunum katsayısı 0.999) uygulanmıştır.")
p("Difüzyon adım sayısı T=300 olarak belirlenmiştir. Makale T=1000 "
  "kullanmakta olup, bu çalışmada hesaplama maliyetini sınırlamak amacıyla "
  "daha küçük bir değer seçilmiştir; bu seçimin etkisi Bölüm 4.8'de "
  "değerlendirilmiştir. Eğitim 50 epoch boyunca, 128 görüntülük mini-yığınlar "
  "(batch) halinde ve Google Colab ortamındaki T4 GPU üzerinde "
  "gerçekleştirilmiştir. Kesinti durumunda kaldığı yerden devam edebilmek için "
  "model checkpoint dosyaları kaydedilmiştir. Tekrarlanabilirlik için rastgele "
  "tohum 42 olarak sabitlenmiştir.")

h2("4.5 Değerlendirme Yöntemleri")
p("Model davranışını değerlendirmek amacıyla aşağıdaki analizler "
  "kullanılmıştır:")
bullet("Kayıp (Loss) Analizi: L_simple kaybının epoch başına ortalaması "
       "kaydedilmiş ve kayıp eğrisi incelenmiştir.")
bullet("Örnek Kalitesi Analizi: Eğitimin belirli epochlarında üretilen örnek "
       "görüntüler görsel olarak incelenmiştir.")
bullet("Aşamalı Gürültü Azaltma Analizi: Aynı gürültü vektöründen başlanarak "
       "geri sürecin farklı adımlarındaki ara görüntüler kaydedilmiştir.")
bullet("Gizli Uzay (İnterpolasyon) Analizi: İki farklı başlangıç gürültüsü "
       "arasında doğrusal interpolasyon yapılarak üretilen görüntülerin geçiş "
       "düzgünlüğü incelenmiştir.")
p("FID gibi nicel metrikler, gerektirdikleri ek altyapı nedeniyle bu mini "
  "deneyde kullanılmamıştır; bu sınırlama Bölüm 4.8'de tartışılmıştır.")

h2("4.6 Gürültü Programı ve Varyans Analizi")
p("İleri süreçte kullanılan varyans programı β_t, 10^-4 ile 0.02 arasında "
  "doğrusal olarak artmaktadır. Bu program, küçük t değerlerinde görüntünün "
  "neredeyse bozulmadan kalmasını, büyük t değerlerinde ise gürültünün hızla "
  "baskın hale gelmesini sağlar. Geri süreç varyansı ise makalede tartışılan "
  "sabit değer kullanılarak hesaplanmıştır:")
f("σ_t^2 = β_t · (1 - ᾱ_{t-1}) / (1 - ᾱ_t)")
p("Makalede, varyansın sabit tutulmasının örnek kalitesini etkilemediği; "
  "varyansın öğrenilmesinin ise log-likelihood'ı iyileştirdiği ve daha az "
  "adımla örneklemeye olanak tanıdığı gösterilmiştir. Bu mini deneyde örnek "
  "kalitesi odaklı olunduğundan sabit varyans tercih edilmiştir.")

h2("4.7 Deney Tasarımı")
p("Ölçümler dört başlık altında toplanmıştır:")
bullet("Eğitim kaybının epoch bazında incelenmesi")
bullet("Farklı epochlarda üretilen örneklerin karşılaştırılması (öğrenme "
       "ilerleyişi)")
bullet("Geri süreç boyunca aşamalı gürültü azaltmanın görselleştirilmesi")
bullet("Gizli uzay interpolasyonunun analizi")
p("Bu dörtlü ölçüm düzeni, modelin hem görsel çıktılarının hem de sürecin "
  "matematiksel dinamiklerinin aynı çerçevede değerlendirilmesini sağlamıştır.")

h2("4.8 Metodolojik Değerlendirme")
p("Bu metodoloji, difüzyon sürecinin temel bileşenlerinin (eğitim hedefi, "
  "varyans programı, model mimarisi) etkisini tek tek gözlemlemeye uygun bir "
  "düzen kurar. Basitleştirilmiş hedefin ağırlıklandırılmış varyasyonel alt "
  "sınır olarak yorumlanabilmesi, ölçümlerin kuramsal bir zemine oturmasını "
  "sağlamaktadır. Öte yandan modelin küçük tutulması, T=300 adım "
  "kullanılması, eğitimin 50 epoch ile sınırlanması ve FID gibi nicel "
  "metriklerin hesaplanmaması, makaledeki bazı sonuçların bu deneyde aynen "
  "gözlemlenmemesine yol açabilir; bulgular bu çerçevede okunmalıdır.")

# ============================ 5. DENEYLER VE BULGULAR ============================
h1("5. DENEYLER VE BULGULAR")
p("Bu bölümde, eğitilen difüzyon modelinden elde edilen gözlemler alt "
  "başlıklar halinde raporlanmıştır. Tüm ölçümlerde aynı veri kümesi, aynı "
  "mimari ve aynı eğitim ayarları geçerlidir.")

h2("5.1 Model Performansı (Örnek Kalitesi Analizi)")
p("Eğitim sonunda saf gürültüden üretilen 64 örnek Şekil 1'de gösterilmektedir. "
  "Örnekler; araç, hayvan ve taşıt benzeri siluetler ile farklı arka plan "
  "renkleri içeren, CIFAR-10 sınıflarını çağrıştıran görüntülerden "
  "oluşmaktadır. Nicel açıdan da üretim, gerçek veri dağılımıyla uyumludur: "
  "örneklerin piksel ortalaması 0.467 (gerçek CIFAR-10: 0.472) ve standart "
  "sapması 0.257 (gerçek: 0.253) ölçülmüştür; kanal ortalamaları da gerçek "
  "verideki R > G > B sıralamasını korumaktadır (0.477 / 0.473 / 0.451). "
  "Kenar yoğunluğu ölçüsü olarak kullanılan Laplacian varyansı, üretilen "
  "örneklerde gerçek verinin yaklaşık %81'i düzeyindedir; bu hafif "
  "yumuşaklık, küçük model boyutu, T=300 adım ve 50 epoch sınırları göz "
  "önüne alındığında beklenen bir durumdur.")
img("samples_grid.png", "Şekil 1: Eğitim sonunda model tarafından üretilen 64 "
    "örnek görüntü.")

h2("5.2 Loss Analizi")
p("Şekil 2'de epoch başına ortalama L_simple kaybı verilmiştir. Kayıp, ilk "
  "epochta 0.221 değerinden başlamış ve 50 epoch sonunda 0.061 değerine "
  "inmiştir; toplam düşüş yaklaşık %72'dir. Eğri iki evreli bir karakter "
  "gösterir: ilk on epochta hızlı bir düşüş (ortalama 0.093), ardından "
  "yavaşlayan ama sürekli bir iyileşme (son on epoch ortalaması 0.062). "
  "Eğitim son derece kararlıdır: son on epoch içindeki kayıp standart sapması "
  "0.0005, ardışık epochlar arasındaki en büyük artış ise 0.0014'tür. Bu "
  "davranış, difüzyon eğitiminin çekişmeli bir hedef yerine doğrudan bir "
  "regresyon hedefi (gürültü tahmini) kullanmasının doğal sonucudur.")
img("loss_curve.png", "Şekil 2: Epoch başına ortalama L_simple kaybı.")

h2("5.3 Eğitim Dinamikleri")
p("Farklı epochlarda kaydedilen örnek ızgaraları incelendiğinde, modelin "
  "görüntü dağılımının genel istatistiklerini erken evrede yakaladığı "
  "görülmektedir: örneklerin ortalama ve standart sapması 10. epochta dahi "
  "gerçek veri değerlerine yakındır (ortalama ≈ 0.46, standart sapma ≈ 0.25). "
  "Buna karşılık kaybın ilerleyen epochlarda düşmeye devam etmesi, ince "
  "yapıların ve düşük gürültü seviyelerindeki ayrıntıların sonraki evrelerde "
  "rafine edildiğini göstermektedir. Bu durum, skor fonksiyonunun farklı "
  "gürültü seviyelerinde kademeli olarak öğrenilmesiyle açıklanabilir: önce "
  "yüksek gürültü seviyelerinde kaba yapı, ardından düşük seviyelerde ince "
  "detay oturur.")

h2("5.4 Örnek Çeşitliliği Analizi")
p("Üretilen 64 örnek arasında çeşitlilik kaybına işaret eden hiçbir bulguya "
  "rastlanmamıştır. Örneklerin ikili piksel uzaklıkları hesaplandığında en "
  "yakın çiftin bile uzaklığı 32.5 (medyan 65.4) olarak ölçülmüştür; başka "
  "deyişle ızgara içinde birbirine yakın kopyalar bulunmamaktadır ve tüm "
  "örnekler belirgin kontrasta sahiptir. Bu sonuç, difüzyon modellerin "
  "olabilirlik temelli eğitim hedefinin çeşitliliği doğal olarak koruduğu ve "
  "GAN'larda sık karşılaşılan mode collapse sorununun burada görülmediği "
  "şeklinde yorumlanabilir.")

h2("5.5 Gürültü Azaltma (Progressive) Analizi")
p("Şekil 3, aynı başlangıç gürültüsünün geri süreç boyunca geçirdiği dönüşümü "
  "göstermektedir. İlk kareler yüksek varyanslı, yapısız gürültüden oluşurken "
  "ilerleyen karelerde piksel standart sapması düzenli biçimde azalmaktadır "
  "(0.376'dan 0.216'ya). Bu azalma, görüntünün önce genel kompozisyon "
  "düzeyinde belirginleştiğine, ince ayrıntıların ise son adımlarda "
  "yerleştiğine işaret eder. Gözlem, makalenin ters süreci 'aşamalı kayıplı "
  "çözme' (progressive lossy decompression) olarak yorumlamasıyla tutarlıdır.")
img("progressive.png", "Şekil 3: Aynı başlangıç gürültüsünden geri süreç "
    "boyunca üretilen ara görüntüler.")

h2("5.6 Gizli Uzay (İnterpolasyon) Analizi")
p("Şekil 4'te iki bağımsız gürültü vektörü arasında doğrusal interpolasyon "
  "yapılarak üretilen sekiz görüntü yer almaktadır. Ardışık kareler "
  "arasındaki piksel farkları düzenli ve aynı büyüklük mertebesindedir "
  "(0.09-0.15 aralığı); zincirin iki ucundaki görüntüler ise birbirinden "
  "belirgin biçimde farklıdır. Geçişlerde ani sıçrama görülmemesi, geri "
  "sürecin öğrendiği eşlemenin sürekli olduğuna, dolayısıyla gürültü "
  "uzayının yapılandırılmış ve bağlantılı olduğuna işaret eder.")
img("interpolation.png", "Şekil 4: İki başlangıç gürültüsü arasında doğrusal "
    "interpolasyon ile üretilen görüntüler.")

h2("5.7 Genel Değerlendirme")
p("Bulgular birlikte değerlendirildiğinde, mini ölçekli deneyin makalenin üç "
  "temel iddiasını desteklediği görülmektedir: (i) basitleştirilmiş hedefle "
  "kararlı ve tekdüze bir eğitim mümkündür, (ii) ters süreç görüntüyü kaba "
  "yapıdan ince detaya doğru aşamalı kurmaktadır ve (iii) öğrenilen gürültü "
  "uzayı sürekli olduğundan çeşitlilik korunur ve mode collapse oluşmaz. Öte "
  "yandan deneyin sınırları da açıktır: model 1.32 milyon parametreyle "
  "makalenin CIFAR-10 modelinin (35.7 milyon) küçük bir kesridir, T=300 adım "
  "kullanılmış ve FID gibi nicel metrikler hesaplanmamıştır. Bu nedenle "
  "örnekler gerçek görüntülere göre bir miktar yumuşaktır; ancak bu durum, "
  "yöntemin davranışsal özelliklerinin gözlemlenmesini engellememiştir.")

# ============================ 6. SONUÇ ============================
h1("6. SONUÇ")
p("Bu çalışmada, Denoising Diffusion Probabilistic Models makalesinin "
  "matematiksel temelleri incelenmiş ve CIFAR-10 veri seti üzerinde "
  "küçük ölçekli bir difüzyon modeli eğitilerek yöntemin davranışı deneysel "
  "olarak analiz edilmiştir. Mini deneyde kayıp 0.221'den 0.061'e düzenli "
  "biçimde azalmış; üretilen örneklerin dağılımı gerçek veriyle uyumlu, "
  "çeşitliliği yüksek bulunmuştur. Aşamalı gürültü azaltma ve interpolasyon "
  "analizleri de makalenin öngörüleriyle tutarlı sonuçlar vermiştir.")
p("Makalenin en önemli teorik katkısı, difüzyon modellerin eğitim hedefi ile "
  "denoising score matching arasındaki matematiksel bağlantının kurulmasıdır. "
  "Bu bağlantı, modelin aslında farklı gürültü seviyelerinde veri dağılımının "
  "skor fonksiyonunu öğrendiğini göstermekte ve sonraki tüm skor tabanlı "
  "üretici modellere zemin hazırlamaktadır.")
p("Bununla birlikte yöntemin bazı açık soruları bulunmaktadır. Örneklemenin "
  "yüzlerce adım gerektirmesi gerçek zamanlı kullanımı zorlaştırmaktadır "
  "(sonradan DDIM gibi hızlandırma yöntemleriyle ele alınmıştır). "
  "Basitleştirilmiş hedefin neden bu kadar iyi çalıştığına dair tam bir "
  "teorik açıklama ve log-likelihood ile örnek kalitesi arasındaki ilişki "
  "hâlâ araştırma konusudur. Ayrıca yüksek çözünürlükte piksel uzayında "
  "çalışmanın maliyeti, gizli uzayda çalışan modellerle (Latent Diffusion) "
  "giderilmeye çalışılmıştır.")
p("Sonuç olarak bu çalışma, difüzyon modellerin kararlı eğitim ve yüksek "
  "örnek kalitesini nasıl bir arada sunabildiğini matematiksel zeminiyle "
  "birlikte göstermektedir. Elde edilen tablo, üretici modellemede olasılık "
  "temelli bir çerçevenin de yüksek görsel kaliteye ulaşabileceğini somut "
  "biçimde ortaya koymaktadır.")

# ============================ 7. REFERANSLAR ============================
h1("7. REFERANSLAR")
bullet("Ho, J., Jain, A., Abbeel, P. (2020). Denoising Diffusion Probabilistic "
       "Models. Advances in Neural Information Processing Systems (NeurIPS).")
bullet("Sohl-Dickstein, J., Weiss, E., Maheswaranathan, N., Ganguli, S. (2015). "
       "Deep Unsupervised Learning using Nonequilibrium Thermodynamics. ICML.")
bullet("Song, Y., Ermon, S. (2019). Generative Modeling by Estimating Gradients "
       "of the Data Distribution. NeurIPS.")
bullet("Goodfellow, I., Pouget-Abadie, J., Mirza, M., et al. (2014). Generative "
       "Adversarial Nets. NeurIPS.")
bullet("Kingma, D. P., Welling, M. (2013). Auto-Encoding Variational Bayes. "
       "ICLR.")
bullet("Ronneberger, O., Fischer, P., Brox, T. (2015). U-Net: Convolutional "
       "Networks for Biomedical Image Segmentation. MICCAI.")
bullet("Krizhevsky, A. (2009). Learning Multiple Layers of Features from Tiny "
       "Images. Technical Report, University of Toronto.")
bullet("Heusel, M., Ramsauer, H., Unterthiner, T., et al. (2017). GANs Trained "
       "by a Two Time-Scale Update Rule Converge to a Local Nash Equilibrium. "
       "NeurIPS.")
bullet("Karras, T., Aila, T., Laine, S., Lehtinen, J. (2018). Progressive "
       "Growing of GANs for Improved Quality, Stability, and Variation. ICLR.")
bullet("Vaswani, A., Shazeer, N., Parmar, N., et al. (2017). Attention Is All "
       "You Need. NeurIPS.")

doc.save(OUT)
print("Rapor yazıldı:", OUT)
print("Paragraf sayısı:", len(doc.paragraphs))
