# المرجع الشامل لمشروع CyberShield AI

**شرح تفصيلي لمجلدات المشروع وملفاته والشيفرات البرمجية فيه، مع التقرير التشغيلي الكامل**

> هذا الملف هو المرجع التوثيقي البنيوي للمشروع: يشرح كل مجلد وكل ملف فيه، ويتناول كل ملف برمجي (الدفاتر `00`–`10` وواجهة `app.py`) خليةً خليةً مع مقتطفات من الشيفرة وشرح مفصل لهياكلها، ثم يختم بتقرير تشغيلي يوضح كيفية تشغيل المشروع من الصفر حتى واجهة العرض. أما سرد التجربة ونتائجها وتحليلها فيُقرأ في `TRAINING_REPORT.md`، وخططها وتصميمها في `IMPLEMENTATION_PLAN.md` و`FINAL_REPORT.md`. كل الأرقام الواردة هنا مستخرجة من ملفات `artifacts/` و`models/metrics.json` الناتجة عن التشغيل الفعلي.

---

## جدول المحتويات

1. [البنية العامة للمشروع](#1-البنية-العامة-للمشروع)
2. [الملفات في جذر المشروع](#2-الملفات-في-جذر-المشروع)
3. [خلية الإعداد المشترك بين الدفاتر](#3-خلية-الإعداد-المشترك-بين-الدفاتر)
4. [مجلد notebooks — شرح الدفاتر والشيفرات](#4-مجلد-notebooks--شرح-الدفاتر-والشيفرات)
5. [مجلد data — البيانات الخام والوسيطة والمعالجة](#5-مجلد-data--البيانات-الخام-والوسيطة-والمعالجة)
6. [مجلد artifacts — مخرجات التجربة المنظمة](#6-مجلد-artifacts--مخرجات-التجربة-المنظمة)
7. [مجلد models — النماذج المدربة](#7-مجلد-models--النماذج-المدربة)
8. [مجلد plots — المخططات](#8-مجلد-plots--المخططات)
9. [مجلد docs — وثائق التصميم](#9-مجلد-docs--وثائق-التصميم)
10. [مجلد app — واجهة Streamlit وشرح شفرتها](#10-مجلد-app--واجهة-streamlit-وشرح-شفرتها)
11. [مجلدا app_bundle وreports](#11-مجلدا-app_bundle-وreports)
12. [التقرير التشغيلي](#12-التقرير-التشغيلي)

---

## 1. البنية العامة للمشروع

يقع المشروع في المجلد `CyberShield/` ويبلغ حجمه الكلي على القرص نحو **1.9 GB**، يتركّز معظمه في البيانات الخام والوسيطة القابلة لإعادة التوليد، بينما لا يتجاوز حجم الجزء الجوهري القابل للنشر (شيفرة + نماذج + مخططات + تقارير) نحو 19 MB. تتبنى البنية مبدأ «خط أنابيب متسلسل» (Sequential Pipeline): كل دفتر Jupyter يقرأ مخرجات الدفتر الذي قبله من مجلدات محددة، ويكتب مخرجاته في مجلدات محددة، بحيث يمكن تتبع أي رقم في أي تقرير إلى الملف الذي وُلّد منه.

### 1.1 شجرة المجلدات والملفات

```
CyberShield/
├── README.md                        → بطاقة تعريف المشروع ونقطة الدخول
├── IMPLEMENTATION_PLAN.md           → خطة التنفيذ التفصيلية (التصميم قبل التنفيذ)
├── FINAL_REPORT.md                  → التقرير النهائي للتجربة
├── TRAINING_REPORT.md               → التقرير التدريبي الشامل (من البيانات إلى النتائج)
├── PROJECT_DOCUMENTATION.md         → هذا الملف (المرجع البنيوي والتشغيلي)
├── dos_test_record.csv              → سجل DoS حقيقي مستخرج للاختبار (يولّده الدفتر 10)
├── cybershield_app_bundle.zip       → حزمة الواجهة الجاهزة (يولّدها الدفتر 09)
├── .gitignore                       → قواعد رفع GitHub (استثناء البيانات الكبيرة)
├── notebooks/                       → 11 دفتر Jupyter (00 → 10): خط الأنابيب كاملاً
├── data/                            → البيانات: خام / وسيطة / معالجة (1.86 GB)
│   ├── README.md                    → توضيح استعادة البيانات لزوار المستودع
│   ├── raw/                         → الملف الأصلي CSV + الأرشيف المضغوط
│   ├── interim/                     → نسخ Parquet وسيطة (خام منظّم + نظيف كامل)
│   └── processed/                   → الانقسامات النهائية: train/val/test/test_natural
├── artifacts/                       → 17 ملف JSON/CSV/NPZ: سجل كل خطوة وأرقامها
├── models/                          → 8 ملفات: النماذج الخمسة + المعالجة + المقاييس
├── plots/                           → 22 مخططاً PNG بدقة 300 DPI + أرشيف RAR
├── docs/                            → 12 ملف Markdown: وثائق التصميم والتشغيل
├── app/                             → نسخة الواجهة المحلية (app.py + requirements.txt)
├── app_bundle/                      → حزمة الواجهة الكاملة (app.py + models/ مصغّرة)
└── reports/
    └── RESULTS_AUTO.md              → تقرير النتائج المولّد آلياً من الدفتر 09
```

### 1.2 وصف المجلدات

| المجلد | الحجم التقريبي | الدور في خط الأنابيب | يُرفع إلى GitHub؟ |
|---|---|---|---|
| `notebooks/` | 2.6 MB | الشيفرة التنفيذية الكاملة للتجربة (Colab) | نعم |
| `data/` | 1,860.8 MB | البيانات الخام والوسيطة والمعالجة | لا (يُستثنى بالكامل؛ مع `data/README.md` لشرح الاستعادة) |
| `artifacts/` | 52.4 MB | سجلات JSON/CSV لكل خطوة + مصفوفات NumPy مضغوطة | جزئياً (كل شيء عدا `*.npz`) |
| `models/` | 9.9 MB | النماذج النهائية المدربة وملف المعالجة | نعم |
| `plots/` | 11 MB | كل المخططات الناتجة (22 PNG) | نعم (PNG فقط؛ يُستثنى `plots.rar`) |
| `docs/` | ~0.1 MB | وثائق التصميم والتشغيل والمعجم | نعم |
| `app/` | ~0.01 MB | شيفرة الواجهة الجاهزة للتشغيل المحلي | نعم |
| `app_bundle/` | 12.2 MB | حزمة الواجهة المستقلة (شيفرة + نماذج + صور) | لا (تُستثنى؛ البديل المنشور هو `cybershield_app_bundle.zip` عند الرغبة) |
| `reports/` | ~0.02 MB | تقارير Markdown المولّدة آلياً | نعم |

### 1.3 فلسفة البنية

جرى اختيار فصلُ الشيفرات (الدفاتر) عن البيانات (`data/`) عن المخرجات الرقمية (`artifacts/`) عن النماذج (`models/`) عن المخططات (`plots/`) عن التقارير النصية (`reports/` و`docs/`) وفق مبدأ **قابلية التتبع** (Traceability): فأي رقم في التقرير النهائي يجب أن يُرجَع إلى ملف ملموس في `artifacts/`، وأي ملف في `artifacts/` يجب أن يُرجَع إلى الخلية التي أولدته في أحد الدفاتر. كما تحترم البنية مبدأ **قابلية إعادة التشغيل** (Reproducibility): حذف أي مجلد مخرجات لا يُفقد شيئاً لا يمكن توليده مجدداً، لأن الدفاتر تُعيد بناء كل شيء من الملف الأصلي `cleaned_improved_cicids2017.csv` وحده، وبذرة عشوائية موحّدة `RANDOM_STATE = 42`.

---

## 2. الملفات في جذر المشروع

### 2.1 `README.md`

بطاقة تعريف المشروع ونقطة الدخول الأولى للقارئ. يعرّف بالمشروع (نظام كشف الهجمات السيبرانية بالذكاء الاصطناعي على بيانات CICIDS2017)، ويعرض هيكل المستودع، وملخص النتائج الرئيسية، وطريقة تشغيل الدفاتر والواجهة بإيجاز، مع توجيه القارئ إلى الوثائق الأكثر تفصيلاً. صُمم ليكون أول ما يظهر في صفحة GitHub.

### 2.2 `IMPLEMENTATION_PLAN.md`

وثيقة خطة التنفيذ (نحو 30 KB) التي كُتبت **قبل** بناء أي شيء، وتُؤرشِف القرارات التصميمية المبكرة: تحديد المشكلة وأهدافها ومعايير نجاحها القابلة للقياس، وتحليل موقع البيانات الأصلي، واختيار عائلات الهجوم، وتصميم المعالجة، واختيار الخوارزميات الخمس ومبررات كل اختيار، وتصميم بروتوكول التقييم (العينة الطبقية 70/15/15، واختبار التوزيع الطبيعي، واختبار TCP فقط، وتجربة إزالة Protocol)، ثم جدول المهام المرحلي. قيمتها أنها تُثبت أن التجربة لم تكن ارتجالية بل مُخططة، وأن كل خطوة لاحقة لها مرجع قرار سابق فيها.

### 2.3 `FINAL_REPORT.md`

التقرير النهائي للتجربة (نحو 33 KB): يوثّق ما نُفّذ فعلاً وكيف، ويعرض النتائج النهائية مقارنةً بمعايير النجاح المعلنة في الخطة،ويناقش التفسيرات والقيود والتوصيات. يمثل الصيغة المرحلية للتقرير قبل التوسع الكامل الذي جرى لاحقاً في `TRAINING_REPORT.md`.

### 2.4 `TRAINING_REPORT.md`

التقرير التدريبي الشامل (نحو 90 KB، 459 سطراً): سرد أكاديمي متسلسل لمنهجية التجربة كاملة من تثبيت البيانات إلى النتائج النهائية، مبني حصراً على أرقام `artifacts/`، ويتضمن 22 مخططاً مُضمّناً بصيغة `![الشكل N — ...](plots/xxx.png)` مع تحليل لكل منها. هو المرجع الأول لفهم **ماذا حدث** في التجربة ولماذا، أما هذا الملف (`PROJECT_DOCUMENTATION.md`) فهو المرجع لفهم **كيف بُني المشروع** و**كيف يُشغَّل**.

### 2.5 `dos_test_record.csv`

ملف CSV صغير (نحو 1.9 KB) يحوي سجلاً واحداً حقيقياً من فئة DoS مستخرجاً من `data/processed/test.parquet` (بدون عمود التصنيف)، يولّده الدفتر `10_streamlit_app.ipynb` في خليته الأخيرة، والغرض منه تجهيز ملف جاهز لرفعه في الواجهة عبر خيار «رفع ملف CSV» أثناء العرض التوضيحي (Demo)، فيظهر للجمهور كيف تُصنّف الواجهة حركةً هجوميةً لم ترها من قبل.

### 2.6 `cybershield_app_bundle.zip`

الحزمة المضغوطة (نحو 8.4 MB) التي يولّدها الدفتر `09_comparison_and_report.ipynb` في خليته الأخيرة عبر `shutil.make_archive` من مجلد `app_bundle/`. الغرض منها توزيع الواجهة كملف واحد قابل للنقل: يكفي فك الضغط وتثبيت المتطلبات ثم `streamlit run app.py` دون الحاجة إلى أي شيء آخر من المشروع.

### 2.7 `.gitignore`

ملف قواعد الاستثناء لـ Git (أُنشئ استعداداً للنشر على GitHub). يستثني: مجلد `data/` بالكامل (البيانات ضخمة وقابلة لإعادة التوليد)، وملفات `artifacts/*.npz` الثلاثة (نحو 52 MB من المصفوفات القابلة لإعادة التوليد)، ومجلد `app_bundle/` وملف `cybershield_app_bundle.zip` (توليد ثانوي)، و`plots/*.rar`، والمجلدات المؤقتة (`__pycache__/`، `.ipynb_checkpoints/`، `.kilo/`، `.streamlit/`). أثره أن حجم المستودع المنشور ينخفض من نحو 1.9 GB إلى نحو 19 MB دون فقدان أي شيفرة أو نموذج أو نتيجة.

### 2.8 `data/README.md`

ملف توضيحي صغير داخل مجلد البيانات يبقى ظاهراً في المستودع بعد استثناء محتوى المجلد من الرفع؛ يشرح للزائر أن البيانات غير مرفوعة لحجمها، وكيف يُعيد توليدها بالدفاتر من الملف الأصلي (أو عبر حزمة `idsdata` البديلة المذكورة في الدفتر 00).

---

## 3. خلية الإعداد المشترك بين الدفاتر

تبدأ كل الدفاتر العشرة (`01`–`10`) بخلية إعداد متطابقة حرفياً، وهي حجر الأساس في قابلية إعادة التشغيل. هيكلها كما يلي:

```python
import os, sys, json, time, warnings
warnings.filterwarnings('ignore')

try:                                   # ربط Google Drive عند التشغيل على Colab
    from google.colab import drive
    drive.mount('/content/drive')
    IN_COLAB = True
except ImportError:
    IN_COLAB = False

def P(name, default):
    """قيمة إعداد؛ يمكن تجاوزها بمتغير بيئة CS_<name> (للاختبار المحلي فقط)."""
    v = os.environ.get('CS_' + name)
    return type(default)(v) if v is not None else default

PROJECT_DIR = P('PROJECT_DIR', '/content/drive/MyDrive/CyberShield')
RAW_CSV     = P('RAW_CSV', f'{PROJECT_DIR}/data/raw/cleaned_improved_cicids2017.csv')
INTERIM     = f'{PROJECT_DIR}/data/interim'
PROCESSED   = f'{PROJECT_DIR}/data/processed'
ARTIFACTS   = f'{PROJECT_DIR}/artifacts'
MODELS      = f'{PROJECT_DIR}/models'
PLOTS       = f'{PROJECT_DIR}/plots'
REPORTS     = f'{PROJECT_DIR}/reports'

for d in [INTERIM, PROCESSED, ARTIFACTS, MODELS, PLOTS, REPORTS]:
    os.makedirs(d, exist_ok=True)

LABEL_COL    = 'Label'      # عمود الوسم الأصلي (16 فئة)
BENIGN_NAME  = 'BENIGN'     # اسم الحركة الطبيعية في الملف
TYPE_COL     = 'type'       # عمود نوع الحركة بعد الدمج في عائلات
NORMAL_NAME  = 'Normal'
RANDOM_STATE = 42

import numpy as np, pandas as pd
import random
np.random.seed(RANDOM_STATE); random.seed(RANDOM_STATE)

pd.set_option('display.max_columns', 100)
pd.set_option('display.width', 200)
pd.set_option('display.float_format', lambda v: f'{v:,.4f}')

def save_json(obj, path):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=2,
                  default=lambda o: o.item() if hasattr(o, 'item') else str(o))
    print('saved:', path)

def load_json(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)

print('Colab:', IN_COLAB, '| PROJECT_DIR =', PROJECT_DIR)
```

وتُشرح بنيتها في الفقرات الآتية. أما **كشف البيئة** فيُنجز عبر البنية `try/except ImportError` حول استيراد `google.colab`: ففي Colab يُركَّب Drive عند المسار `/content/drive` ويصرَّح `IN_COLAB = True`، وفي أي بيئة أخرى (جهاز محلي بخطوط أنابيب GPU أو CPU) يُتجاهل الاستيراد ويصرَّح `IN_COLAB = False`، فتعمل الشيفرة نفسها في البيئتين دون تعديل.

وأما **دالة الإعداد `P(name, default)`** فهي آلية موحّدة لقراءة الإعدادات: تبحث عن متغير بيئة اسمه `CS_<name>` (مثل `CS_PROJECT_DIR` أو `CS_TARGET_TOTAL`)، فإن وُجد تعيده محوّلاً إلى نوع القيمة الافتراضية (`type(default)(v)`)، وإلا أعادت الافتراضي. أهميتها أنها تسمح بتشغيل الخط كله محلياً أو بتكوينات تجريبية مختلفة (عينة أصغر، نماذج شجرية فقط) **دون تعديل سطر واحد من الشيفرة**، مع بقاء الافتراضيات مضبوطة على تشغيل Colab الموثّق.

وتُعرَّف **المسارات** كلها اشتقاقاً من `PROJECT_DIR` واحد (قابل للتجاوز عبر `CS_PROJECT_DIR`)، وتُنشأ المجلدات الستة (`INTERIM, PROCESSED, ARTIFACTS, MODELS, PLOTS, REPORTS`) شرطياً بـ `os.makedirs(..., exist_ok=True)` في أول تشغيل، فلا يحتاج المستخدم إلى إنشاء أي بنية يدوياً.

وتُثبَّت **ثوابت البيانات** مرة واحدة: `LABEL_COL='Label'` (عمود الوسم الأصلي بـ16 فئة)، و`BENIGN_NAME='BENIGN'`، و`TYPE_COL='type'` (عمود العائلات بعد الدمج)، و`NORMAL_NAME='Normal'`، و`RANDOM_STATE=42` الذي يُغرس أيضاً في `np.random.seed` و`random.seed` لضمان ثبات العينات والتقسيمات والتدريب بين التشغيلات.

وأخيراً توفر الخلية **دالتَي التسلسل** `save_json` (كتابة JSON بترميز UTF-8 وإزاحة بصرية، مع محوّل `default` يحوّل أنواع NumPy إلى أنواع Python قابلة للتسلسل ويطبع المسار المحفوظ) و`load_json`، وهما الأساسان اللذان يبني عليهما تبادل النتائج بين الدفاتر عبر مجلد `artifacts/`، إضافة إلى ضبط `pandas` لعرض 100 عمود وعرض 200 حرف وتنسيق أرقام بفواصل الآلاف.

---

## 4. مجلد notebooks — شرح الدفاتر والشيفرات

يضم المجلد أحد عشر دفتر Jupyter مرقّمة ترقياً تنفيذياً من `00` إلى `10`. الدفتر `00` للإعداد، والدفاتر `01`–`04` لتحضير البيانات، و`05`–`06` للتدريب، و`07`–`09` للتقييم والمقارنة والتغليف، و`10` للواجهة. لكل دفتر غرض وحيد ومخرجات محددة، ويقرأ فقط من مخرجات سابقيه. فيما يلي شرح كل دفتر: تعريفه، ثم خلاياه البرمجية وما تفعله، مع مقتطفات الشيفرة الهيكلية فيه.

### 4.0 الدفتر `00_setup_colab.ipynb` — الإعداد والتحقق من البيئة

**الغرض:** تهيئة بيئة التشغيل وتوثيق إصداراتها، والتحقق من وجود ملف البيانات الأصلي قبل البدء. **الزمن التقريبي:** دقيقتان.

| الخلية | الوظيفة |
|---|---|
| 1 | خلية الإعداد المشترك (القسم 3) |
| 3 | تثبيت المكتبات على Colab |
| 4 | جمع إصدارات البيئة وحفظها |
| 6 | التحقق من وجود ملف البيانات الأصلي |
| 8 | طباعة شجرة المشروع |

في **الخلية 3** يُشترط التثبيت بوجود Colab (`if IN_COLAB:`)، فتُثبَّت `pyarrow` (بين 19 و24؛ لإصدارات Parquet المتوافقة) ثم `xgboost` و`lightgbm`:

```python
if IN_COLAB:
    !pip install -q "pyarrow>=19,<24"
    !pip install -q xgboost lightgbm
```

وفي **الخلية 4** تُجمع إصدارات كل المكتبات المستخدمة (Python وpandas وnumpy وscikit-learn وxgboost وlightgbm وtensorflow وmatplotlib وseaborn) في قاموس `versions`، ويُضاف إليه حقل `gpu` من `tf.config.list_physical_devices('GPU')`، ثم يُحفظ القاموس كاملاً في `artifacts/environment_versions.json` «لقابلية التكرار» كما يقول تعليق الشيفرة. الناتج الفعلي الموثّق: Python 3.13.18، pandas 2.2.3، numpy 2.4.6، scikit-learn 1.6.1، xgboost 3.4.1، lightgbm 4.6.0، tensorflow 2.21.0، مع GPU متاح.

وفي **الخلية 6** يُفحص وجود `RAW_CSV` عبر `os.path.exists`: إن وُجد طُبع حجمه بالميجابايت وعُرضت أول ثلاثة صفوف من أول ثمانية أعمدة (`pd.read_csv(RAW_CSV, nrows=3).iloc[:, :8]`) للتأكد من سلامة القراءة، وإلا طُبع مسار الرفع المطلوب والبديل (`!pip install idsdata` ثم `!idsdata download cic-ids2017 engelen2021` لتنزيل النسخة المصحّحة مباشرة). وفي **الخلية 8** تُطبع شجرة المشروع ببرمجة `os.walk` مع إزاحة بصرية حسب العمق، لتأكيد أن البنية كاملة قبل البدء.

### 4.1 الدفتر `01_data_exploration.ipynb` — استكشاف البيانات الأصلية

**الغرض:** الفهم الكمي والنوعي للملف الأصلي قبل أي تعديل: البنية، والجودة، والتكرار، والتعارض، والتوزيع، والارتباطات، وجدوى خطة العينة. **المدخلات:** `data/raw/cleaned_improved_cicids2017.csv`. **المخرجات:** `data/interim/raw.parquet`، و`artifacts/eda_summary.json`، والمخططان `01a` و`01b`. **الزمن التقريبي:** 10–15 دقيقة.

**الخلية 1** هي خلية الإعداد المشترك مضافاً إليها استيراد المكتبات الرسومية وضبط `sns.set_theme(style='whitegrid')` وتعريف `SAMPLE_CORR = P('SAMPLE_CORR', 200_000)` وهو حجم العينة التي تُحسب عليها الارتباطات كي لا يتضاعف زمن الحساب على مليوني صف.

و**الخلية 3** تنفّذ التحميل بمنطق التخزين المؤقت: إن كان `data/interim/raw.parquet` موجوداً قُرئ مباشرة، وإلا قُرئ CSV الأصلي (`low_memory=False` لتجنب تخمين الأنواع عموداً عموداً)، ونُظّفت أسماء الأعمدة (`df.columns.str.strip()`) وحُذفت أعمدة `Unnamed*` (أعمدة فهرس زائدة من الحفظ السابق) ونُظّف عمود الوسم (`astype(str).str.strip()`) ثم حُفظ نسخة Parquet. النتيجة الموثقة: 2,099,971 صفاً × 83 عموداً.

و**الخلية 5** تفحص الأنواع: تستخرج `feature_cols` (كل شيء عدا `Label`) و`num_cols` (الرقمية منها) وتعرض لكل عمود نوعه وعدد قيمه الفريدة في جدول واحد، لضمان خلو الملف من الأعمدة النصية غير الوسم.

و**الخلية 7** تفحص الجودة على `X = df[num_cols]`: تعدّ المفقود (`isna().sum()`) واللانهائي (`np.isinf` على المصفوفة كاملة) والسالب (`(X < 0).sum()`) وتجمعها في جدول `quality` لا تعرض إلا صفوفه غير الصفرية. الناتج الموثّق: لا مفقود ولا لانهائي ولا سالب (نسخة «محسّنة» من الملف الأصلي).

و**الخلية 9** تحسب التكرار التام: `dup_mask = df.duplicated(keep='first')` ثم تعرض إجمالي المكرر ونسبته وجدول `by_class` (الإجمالي والمكرر والفريد ونسبة التكرار لكل فئة أصلية). الناتج الموثّق: **384,645 صفاً مكرراً (18.32%)**؛ ويظهر الجدول أن التكرار يتركّز في BENIGN وPortscan وInfiltration-Portscan تحديداً (من 159,066 إلى 1,683 فريداً للـPortscan!)، وهي ملاحظة نوعية ستبرر لاحقاً سياسة التعامل مع التكرار في الدفتر 02.

و**الخلية 10** تكشف **التعارض**: تُحسب بصمة كل صف فريد من الميزات فقط (`pd.util.hash_pandas_object(uniq[num_cols], index=False)`)، ثم تُعدّد عدد الوسوم المختلفة لكل بصمة، وتُستخرج الصفوف التي يتعدد فيها الوسم. الناتج الموثّق: **226 صفاً متعارضاً** (نفس الميزات بوسوم مختلفة)، وهي ظاهرة شائعة في CICIDS2017 وتُستبعد لاحقاً لأنها غير قابلة للتصنيف الصحيح بأي نموذج.

و**الخلية 12** تعرض التوزيع الأصلي: جدول `dist` (عدد ونسبة كل فئة من الـ16)، ثم تقسم الوسوم إلى BENIGN مقابل الهجمات (`is_attack = df[LABEL_COL] != BENIGN_NAME`) وتعرضها في مخططين: أعمدة أفقية بمقياس لوغاريتمي (لاستيعاب تفاوت الفئات من 11 سجلاً إلى 1.59 مليون) ودائرة نسب. يُحفظ المخطط في `plots/01a_class_distribution_original.png`.

و**الخلية 14** تكشف **الأعمدة شبه الثابتة**: تحسب لكل عمود نصيب قيمته الأكثر شيوعاً (`value_counts(normalize=True, dropna=False).iloc[0]`) وتعتبر العمود شبه ثابت إذا تجاوز النصيب 99%، ثم تستكشف أين تظهر القيم المختلفة عن المنوال (توزيع وسومها)، لتقرير إن كانت تحمل معلومة تمييزية أم لا. الناتج الموثّق: عمودان شبه ثابتين هما `Fwd URG Flags` و`Bwd URG Flags`.

و**الخلية 15** تكشف **الأعمدة المتطابقة تاماً**: تحسب بصمة كل عمود رقمي، وتقارن المتشابهات بـ`df[c].equals(...)`، فتُرجع أزواجاً مثل (الأصل، النسخة). الناتج الموثّق: لا يوجد أعمدة متطابقة في هذه النسخة من الملف.

و**الخلية 17** تعرض إحصاءات وصفية (`describe` مع الربيع الأول والوسيط والثالث والمئين 99) لاثنتي عشرة ميزة مفتاحية (`Flow Duration`، `Flow Bytes/s`، `Protocol`...)، و**الخلية 18** تحسب الالتواء (Skewness) والتفرطح (Kurtosis) لكل الميزات الرقمية وتعرض الأعلى التواءً، و**الخلية 20** تعدّ القيم الشاذة بقاعدة IQR (خارج `[Q1 − 1.5·IQR, Q3 + 1.5·IQR]`) لكل ميزة وتعرض الأعلى اثنتي عشرة ميزةً بنسبها المئوية.

و**الخلية 22** تحسب **مصفوفة الارتباط** على عينة عشوائية بحجم `SAMPLE_CORR` (200 ألف) وعلى الأعمدة غير الثابتة فقط، ثم تستخرج أعلى عشرين زوجاً بارتباط مطلق (باستخدام قناع المثلث العلوي `np.triu`)، وتعدّ الأزواج فوق 0.95، وتعرض خريطة حرارية كاملة (18×15 إنشاً) محفوظة في `plots/01b_correlation_heatmap.png`. الناتج الموثّق: **64 زوجاً** بارتباط مطلق > 0.95، وهو ما سيبرر لاحقاً فلترة الارتباط في اختيار الميزات.

و**الخلية 23** تحسب ارتباط كل ميزة بمتغير الهجوم الثنائي (`corrwith`) وتعرض أعلى 15 ميزة ارتباطاً، للتحقق المبدئي من وجود إشارة تصنيفية واضحة في البيانات.

و**الخلية 25** تبني جدولاً متقاطعاً بين الوسم و`Protocol`، وتعرض حصة الطبيعي من كل بروتوكول، وهي التحليلات التي كشفت ضعف مساهمة `Protocol` كمميّز، و**الخلية 27** تفحص صفوف `Total TCP Flow Time > 120×10⁶` (ما يعادل 120 ثانية) وتوزيع وسومها، للتحقق من منطقية قيم مدة التدفق.

و**الخلية 29** تُعريف دالة `to_family(lbl)` التي تدمج الـ16 فئة الأصلية في عائلات:

```python
def to_family(lbl):
    l = str(lbl).strip().lower()
    if l == BENIGN_NAME.lower():            return NORMAL_NAME
    if l in ('infiltration', 'heartbleed'): return 'EXCLUDED'
    if 'ddos' in l:                         return 'DDoS'     # قبل dos
    if l.startswith('dos'):                 return 'DoS'
    if 'portscan' in l:                     return 'PortScan'
    if 'patator' in l:                      return 'Brute Force'
    if 'web attack' in l:                   return 'Web Attack'
    if 'bot' in l:                          return 'Bot'
    return 'UNKNOWN'
```

والترتيب هنا مقصود: فحص `'ddos' in l` **قبل** `l.startswith('dos')` ضروري لأن وسم `DDoS` يبدأ بحرف D لكنه ليس DoS، ولو عُكس الترتيب لاندرج DDoS خطأً في DoS. وتُطبّق الدالة على الصفوف الفريدة وتُعدّ العائلات الناتجة، ثم يُختبر رياضياً شرط المشروع: أن مجموع الطبيعي الفريد والهجمات الفريدة يتجاوز 520 ألفاً — وهو ما تحقّق فعلاً.

و**الخلية 31** تجمع كل ما سبق في قاموس `eda_summary` (الأبعاد، والجودة، والتكرار والتعارض، وتوزيعات الفئات والعائلات، والأعمدة شبه الثابتة، وعدد أزواج الارتباط المرتفع، وأعلى الارتباطات بالهجوم) وتحفظه في `artifacts/eda_summary.json`، ليصبح مرجعاً رقمياً دائماً لأي دفتر أو تقرير لاحق.

### 4.2 الدفتر `02_cleaning_and_labeling.ipynb` — التنظيف والدمج في عائلات

**الغرض:** تحويل الملف الأصلي إلى نسخة نظيفة موسومة بالعائلات، بخطوات محوسبة ومسجّلة ومضبوطة بحدود أمان. **المدخلات:** `data/interim/raw.parquet`. **المخرجات:** `data/interim/clean_full.parquet`، و`artifacts/cleaning_log.csv`، و`artifacts/cleaning_summary.json`، و`artifacts/label_mapping.csv`، والمخطط `plots/02_cleaning_steps_and_families.png`. **الزمن التقريبي:** 5–10 دقائق.

**الخلية 1** هي الإعداد المشترك مضافاً إليها ثوابت التنظيف: `MAX_DROP_PCT = 10.0` (حد التوقف لأي خطوة حذف)، و`REVIEWED_BIG_STEPS = {'drop_exact_duplicates'}` (الخطوات التي راجعناها في الدفتر 01 فلا توقف التشغيل)، و`MIN_FAMILY_RECORDS = P('MIN_FAMILY', 500)` (الحد الأدنى لعائلة تبقى)، و`INFILTRATION_PORTSCAN_AS = 'PortScan'` (قرار دمج وسم `Infiltration - Portscan` مع PortScan بدل استبعاده).

و**الخلية 3** تُعيد تحميل البيانات (من Parquet الوسيط إن وُجد وإلا من CSV) وتنظّف أسماء الأعمدة، ثم **الخلية 5** تُعرف آلة التسجيل التي سترافق كل خطوة لاحقة:

```python
LOG = []

def step(name, before_df, after_df, note=''):
    b, a = len(before_df), len(after_df)
    removed = b - a
    pct = removed / b * 100 if b else 0.0
    dist = after_df[LABEL_COL].value_counts().to_dict() if LABEL_COL in after_df else {}
    LOG.append({'step': name, 'rows_before': b, 'rows_after': a, 'removed': removed,
                'removed_pct': round(pct, 4), 'n_columns': after_df.shape[1], 'note': note,
                'class_counts_after': json.dumps(dist, ensure_ascii=False)})
    print(f'{name:<32} rows {b:>10,} → {a:>10,}  (-{removed:,} | {pct:.2f}%)  cols={after_df.shape[1]}  {note}')
    if pct > MAX_DROP_PCT and name not in REVIEWED_BIG_STEPS:
        raise RuntimeError(f'الخطوة {name} حذفت {pct:.1f}% (> {MAX_DROP_PCT}%). راجعها؛ ...')
    return after_df
```

والبنية تجمع ثلاث وظائف: توثيقاً (إلحاق سجل كامل بالخطوة في `LOG`، بما فيه توزيع الفئات بعدها)، وعرضاً (سطر طباعة موحّد)، و**حماية** (استثناء `RuntimeError` إذا تجاوزت نسبة الحذف 10% ولم تكن الخطوة مُراجَعة مسبقاً)؛ وهذه آلية «إيقاف الأمان» التي تمنع أن يحذف خطأٌ صامتٌ جزءاً كبيراً من البيانات دون انتباه.

ثم تتوالى خطوات التنظيف نفسها: **الخلية 7** تطبع الوسوم الفريدة بعد تنظيف الأسماء وحذف أعمدة `Unnamed` (خطوة `normalize_names_drop_index`)؛ و**الخلية 9** تحوّل اللانهائي إلى مفقود ثم تحذف الصفوف ناقصة القيم (خطوتا `inf_to_nan` و`drop_missing`)؛ و**الخلية 11** تفحص السوالب (لا يوجد)؛ و**الخلية 13** تحذف التكرار التام (`drop_duplicates(keep='first')`) وهي الخطوة الكبرى الموثّقة في `REVIEWED_BIG_STEPS`؛ و**الخلية 15** تحذف الصفوف المتعارضة الوسم بالبصمة نفسها المستخدمة في الدفتر 01؛ و**الخلية 17** تحذف الأعمدة الثابتة والمتطابقة (إن وُجدت)؛ و**الخلية 19** تُطبّق `to_family` الموسّعة (بنسخة الدفتر 02 المضافة إليها حالة `infiltration - portscan`) على عمود الوسم وتتحقق بتأكيد `assert` من خلو النتيجة من `UNKNOWN`؛ و**الخلية 21** تستبعد عائلة `EXCLUDED` (Infiltration وHeartbleed) ثم العائلات النادرة تحت 500 سجل، وتحفظ جدول مطابقة الوسوم بالعائلات في `artifacts/label_mapping.csv`؛ و**الخلية 23** تخفض أنواع الأعمدة (`downcast='integer'` للأعمدة الصحيحة و`float64` للبقية و`category` للعائلة) وتحفظ `clean_full.parquet` و`cleaning_log.csv` وتؤكد التكرار صفرياً قبل الحفظ؛ و**الخلية 24** تبني القاموس `summary` (صفوف البداية والنهاية، والميزات الباقية، والمحذوف، والاستبعادات) وتحفظه في `cleaning_summary.json`؛ و**الخلية 25** ترسم مسار الصفوف عبر الخطوات ومخطط العائلات النهائي؛ و**الخلية 26** تُعيد قراءة الملف المحفوظ وتؤكد بـ`assert` أن التكرار ما زال صفراً بعد إعادة القراءة.

والنتيجة الفعلية الموثقة في `cleaning_log.csv`: البداية 2,099,971 صفاً؛ حذف المكرر 384,645 (18.32%) ليصبح 1,715,326؛ حذف المتعارض 226 ليصبح 1,715,100؛ ثم استبعاد Infiltration وHeartbleed (47 صفاً) ليصبح 1,715,053؛ ثم استبعاد Web Attack النادرة (104 سجلات) ليصبح **1,714,949 صفاً نهائياً** بـ**6 عائلات**: Normal 1,432,904 وDoS 171,634 وDDoS  95,144 وPortScan 7,598 وBrute Force 6,933 وBot 736، وبـ**82 ميزة رقمية** بعد حذف عمود الوسم، دون حذف أي عمود ميزات (القائمتان `dropped_columns` و`identical_columns` فارغتان).

### 4.3 الدفتر `03_sampling_and_split.ipynb` — أخذ العينة والانقسام الطبقي

**الغرض:** بناء عينة متوازنة تتجاوز 500 ألف سجل فريد، وتقسيمها طبقياً 70/15/15، مع بناء مجموعة اختبار بالتوزيع الطبيعي وفحص التسرب. **المدخلات:** `data/interim/blob` — لا، الصحيح: `data/interim/clean_full.parquet`. **المخرجات:** أربعة ملفات `data/processed/*.parquet` و`artifacts/sampling_report.json` والمخطط `plots/03_sample_and_split.png`. **الزمن التقريبي:** 3–5 دقائق.

**الخلية 1** هي الإعداد المشترك مضافاً إليها استيراد `train_test_split` وتعريف إعدادات العينة: `TARGET_TOTAL = 520_000` (الحجم المستهدف للعينة)، و`MIN_TOTAL = 500_000` (شرط المشروع: أكثر من 500 ألف)، و`ATTACK_CAP = 150_000` (سقف كل عائلة هجوم)، و`NORMAL_MIN = 200_000` (أقل عدد للطبيعي لتقدير الإنذارات الكاذبة بثقة)، و`TEST_SIZE = VAL_SIZE = 0.15`.

**الخلية 2** تحمّل `clean_full.parquet`، وتطبع السجلات الفريدة المتاحة لكل نوع (Normal 1,432,904؛ DoS 171,634؛ DDoS 95,144؛ PortScan 7,598؛ Brute Force 6,933؛ Bot 736)، وتؤكد بتأكيد `assert` أن النسخة النظيفة بلا تكرار قبل البدء. **الخلية 3** تعرض إجمالي الصفوف، والتكرار التام، والتكرار عند تجاهل عمود النوع (للتأكد من عدم وجود سجل واحد موسوم بأكثر من عائلة)، وتوزيع الفئات.

**الخلية 5** تبني **خطة المعاينة** بحساب صريح ومسجل:

```python
plan = {}
for t, n in avail.items():
    if t != NORMAL_NAME:
        plan[t] = int(min(n, ATTACK_CAP))       # سقف 150 ألفاً لكل عائلة هجوم
n_att = sum(plan.values())
n_norm = max(TARGET_TOTAL - n_att, NORMAL_MIN)  # الباقي للطبيعي بحد أدنى 200 ألف
n_norm = int(min(n_norm, avail[NORMAL_NAME]))
plan[NORMAL_NAME] = n_norm
```

ثم تعرض جدول `plan_df` (المتاح، والعينة، ونسبة الاحتفاظ، والحصة داخل العينة) وتفرض `assert total > MIN_TOTAL`. والنتيجة الفعلية: DoS وحدها بلغت السقف (150,000 من 171,634 أي 87.4%)، وبقيت العائلات كاملة، فصار مجموع الهجمات 260,411 (50.08%) والطبيعي 259,589 (49.92%) والإجمالي **520,000** سجلاً فريداً.

**الخلية 7** تنفّذ المعاينة الطبقية الفعلية سطراً واحداً لكل عائلة:

```python
parts = [g.sample(n=plan[t], random_state=RANDOM_STATE) for t, g in df.groupby(TYPE_COL)]
sample = pd.concat(parts).sample(frac=1, random_state=RANDOM_STATE)
unused_normal = df[(df[TYPE_COL] == NORMAL_NAME) & (~df.index.isin(sample.index))]
```

فيُسحب من كل عائلة العدد المحدد في الخطة بذرة ثابتة، وتُخلط العينة كلها، ويُحفظ جانباً `unused_normal` (الطبيعي غير المستخدم: 1,173,315 سجلاً) لأنه سيُستخدم بعد قليل لبناء مجموعة التوزيع الطبيعي.

**الخلية 9** تنفّذ **التقسيم الطبقي على مرحلتين** بنسب 70/15/15:

```python
train, tmp = train_test_split(sample, test_size=TEST_SIZE + VAL_SIZE, stratify=sample[TYPE_COL], random_state=RANDOM_STATE)
val, test  = train_test_split(tmp, test_size=TEST_SIZE / (TEST_SIZE + VAL_SIZE), stratify=tmp[TYPE_COL], random_state=RANDOM_STATE)
```

فالمرحلة الأولى تفصل 70% للتدريب، والثانية تقسم الـ30% الباقية مناصفاً بين التحقق والاختبار، مع الحفاظ على نسب كل عائلة في كل مجموعة (`stratify`). والنتيجة: **364,000 تدريب / 78,000 تحقق / 78,000 اختبار**، ويُعرض جدول `split_tbl` بتوزيع كل عائلة في المجموعات الثلاث.

**الخلية 11** تبني **مجموعة الاختبار بالتوزيع الطبيعي**: تحسب نسبة الطبيعي الحقيقية بعد التنظيف `p_nat = 0.8355`، ثم تحدد كم سجلاً طبيعياً إضافياً يلزم إضافته إلى الاختبار كي تصبح نسبة الطبيعي فيه مساوية للنسبة الواقعية:

```python
extra = int(round((p_nat * n_te - n_te_norm) / (1 - p_nat)))
extra = max(0, min(extra, len(unused_normal)))
test_natural = pd.concat([test, unused_normal.sample(n=extra, random_state=RANDOM_STATE)]).sample(frac=1, random_state=RANDOM_STATE)
```

والنتيجة: إضافة **159,507** سجلاً طبيعياً إلى اختبار الـ78,000 فتصبح `test_natural` بـ**237,507** سجلاً فيها الطبيعي 83.55% — أي أن قياس FPR عليها يعكس ما سيحدث في شبكة حقيقية لا في عينة متوازنة.

**الخلية 13** تنفّذ **فحص التسرب** (Leakage Check): تحسب بصمة كل صف من الميزات فقط (`pd.util.hash_pandas_object`) في المجموعات الثلاث (train وval وtest_natural)، وتعدّ التقاطعات بينها، وتفرض `assert sum(leaks.values()) == 0`. والنتيجة الموثقة: `train∩val = 0` و`train∩test = 0` و`val∩test = 0`، أي لا سجل مشترك بين أي مجموعتين.

**الخلية 15** تحفظ المجموعات الأربع في `data/processed/` (`train.parquet` و`val.parquet` و`test.parquet` و`test_natural.parquet`) وتبني تقرير `sampling_report` الشامل (الخطة، والانقسامات، ونسبة الطبيعي، وفحص التسرب) وتحفظه في `artifacts/sampling_report.json`. **الخلية 16** ترسم مخطط `03_sample_and_split.png`: شريطان أفقياً بحجم عينة كل عائلة (بمقياس لوغاريتمي، الأخضر للطبيعي والأحمر للهجمات) وبجانبه أعمدة التقسيم 70/15/15 لكل نوع.

### 4.4 الدفتر `04_feature_selection_and_preprocessing.ipynb` — اختيار الميزات والمعالجة المسبقة

**الغرض:** اختيار أفضل 20 ميزة بمقياسين مستقلين مع فلترة الارتباط، وبناء مسار المعالجة الموحّد (log1p ثم تقسيم معياري) وحفظه، وتوليد المصفوفات الجاهزة للتدريب. **المدخلات:** ملفات `data/processed/*.parquet`. **المخرجات:** `artifacts/arrays_main.npz` و`arrays_noproto.npz` و`feature_selection.json`، و`models/prep.joblib` و`sample_rows.csv`، والمخططان `04a` و`04b`. **الزمن التقريبي:** 5–10 دقائق.

**الخلية 1** هي الإعداد المشترك مع استيراد أدوات الاختيار والمعالجة (`RandomForestClassifier`، `mutual_info_classif`، `StandardScaler`، `LabelEncoder`، `joblib`) وتعريف الإعدادات: `N_FEATURES = 20` (بين 15 و20 حسب وثيقة الخطة)، و`CORR_MAX = 0.95` (أقصى ارتباط مسموح بين ميزتين مختارتين)، و`RF_SUBSAMPLE = 150_000` (حجم العينة لحساب أهمية Random Forest)، و`MI_SUBSAMPLE = 60_000` (حجم العينة لحساب المعلومات المتبادلة، وهي أبطأ حسابياً).

**الخلية 2** تحمّل المجموعات الأربع من `data/processed/`، وتبني قائمة المرشحين `cand` باستبعاد عمودي الوسم والنوع **والميزات الثابتة داخل التدريب** (`train[c].nunique() > 1`) لأن الثابت لا يحمل معلومة، ثم تضبط `LabelEncoder` على عمود العائلات وتستخرج `classes` و`normal_id` (رقم صنف Normal) اللذين سيُحفظان لاحقاً في `prep.joblib` لتستخدمهما كل الدفاتر التالية والواجهة.

**الخلية 4** تحسب **أهمية الميزات بغابة عشوائية أولية** على عينة مدروسة: `frac = RF_SUBSAMPLE / len(train)` مع ضمان حد أدنى 300 صف لكل عائلة صغيرة كي لا تختفي الإشارات النادرة، ثم تدريب `RandomForestClassifier(n_estimators=100, class_weight='balanced')` واستخراج `feature_importances_` مرتبة تنازلياً في السلسلة `imp`.

**الخلية 6** تحسب **المعلومات المتبادلة** (مقياس مستقل غير خطي يلتقط علاقات لا يراها الارتباط الخطي) على عينة 60 ألفاً، ثم تبني جدول `rank` الجامع للمقياسين مع ترتيب كل منهما، وتحسب ارتباط سبيرمان بين ترتيبي المقياسين للتحقق من اتساقهما قبل اعتماد أحدهما لترتيب الاختيار.

**الخلية 8** هي قلب الدفتر: دالة **الاختيار الجشع** (Greedy Selection) التي تمشي على الميزات بترتيب الأهمية وتتخطى أي ميزة يبلغ ارتباطها ميزةً مختارةً سابقاً عتبة 0.95:

```python
def greedy_select(order, k, corr_max, exclude=()):
    chosen, skipped = [], []
    for f in order:
        if f in exclude: continue
        hit = [g for g in chosen if corr_abs.loc[f, g] >= corr_max]
        if hit:
            skipped.append((f, hit[0], round(float(corr_abs.loc[f, hit[0]]), 4)))
            continue
        chosen.append(f)
        if len(chosen) == k: break
    return chosen, skipped

FEATURES, skipped = greedy_select(imp.index, N_FEATURES, CORR_MAX)
FEATURES_NOPROTO, _ = greedy_select(imp.index, N_FEATURES, CORR_MAX, exclude=('Protocol',))
```

وتُنتج المجموعة الأساسية `FEATURES` العشرين: `Bwd Segment Size Avg` (الأهم، 0.0572) ثم `Bwd Packet Length Max` و`PSH Flag Count` و`Fwd Packet Length Mean` و... حتى `Bwd IAT Min`. كما توثّق `skipped` أحد عشر زوجاً مُستبعداً لتكرار المعلومة (مثل `Bwd Packet Length Mean` المرتبط 1.0 بـ`Bwd Segment Size Avg`، و`Total Bwd packets` المرتبط 0.9999 بـ`Total Length of Bwd Packet`). والنتيجة الجوهرية الموثقة: **`Protocol` لم يُختَر أصلاً** ضمن العشرين (أهميته دون المستوى)، ولذلك فإن `FEATURES_NOPROTO` — المجموعة المحسوبة مع استثناره — **تطابق المجموعة الأساسية حرفياً**، وهي حقيقة ستُبسّط التجربة المقابلة في الدفتر 08.

**الخلية 9** ترسم مخطط `04a_feature_importance_selection.png`: أعمدة أهمية أعلى 30 ميزة (الأزرق للمختارة والرمادي للمستبعدة) وخريطة حرارية لارتباطات الميزات العشرين المختارة. **الخلية 10** ترسم `04b_top_features_by_type.png`: صناديق توزيع أعلى ست ميزات (بمقياس log1p) مشروطة بكل نوع حركة، للتحقق البصري من قدرة الميزات على فصل العائلات.

**الخلية 12** تُثبّت **مسار المعالجة الموحّد** الذي سيُستخدم في التدريب والتقييم والواجهة دون أي اختلاف:

```python
def transform(X_df, feats, scaler):
    return scaler.transform(np.log1p(np.clip(X_df[feats].to_numpy(dtype='float64'), 0, None))).astype('float32')

def fit_scaler(feats):
    return StandardScaler().fit(np.log1p(np.clip(train[feats].to_numpy(dtype='float64'), 0, None)))
```

فالسلسلة هي: قصّ السوالب إلى صفر (احتياط) ثم `log1p` (يكبح الالتواء الحاد الذي رصده الدفتر 01) ثم تقسيم معياري `StandardScaler` (مضبوط على التدريب فقط) ثم تحويل إلى `float32` لتوفير الذاكرة. وتُحفظ لكل من المجموعتين (`main` و`noproto`) المصفوفات الجاهزة في `artifacts/arrays_{tag}.npz` بالأسماء `Xtr/ytr/Xva/yva/Xte/yte/Xnat/ynat` إضافة إلى `proto_te/proto_nat` (رقم بروتوكول كل صف اختبار، يُستخدم لاحقاً في تحليل TCP فقط). ثم يُبنى قاموس `prep` الشامل — الميزات، والمقياسان، ووسوم المعالجة، ووسائط وحدود الميزات في التدريب (`medians/mins/maxs` حيث maxs = المئين 99.9)، والأصناف و`normal_id` والبذرة — ويُحفظ في `models/prep.joblib`.

**الخلية 14** تولّد `models/sample_rows.csv`: 30 عينة كحد أقصى من كل عائلة في **الاختبار** مع عمود النوع، مخلوطة — وهي العينات التي ستعرضها الواجهة في وضع «عينة جاهزة». **الخلية 15** تحفظ `artifacts/feature_selection.json`: الميزات والعشرين و`features_noproto`، وحقيقة عدم اختيار Protocol، والزواج المستبعدة، وأهمية RF والمعلومات المتبادلة كاملةً، والأصناف.

### 4.5 الدفتر `05_train_ml_models.ipynb` — تدريب نماذج تعلم الآلة

**الغرض:** تدريب Random Forest وXGBoost وLightGBM بمقاييس عادلة موحّدة، مع توثيق منحنيات التعلم وزمن التدريب وحجم الملف. **المدخلات:** `arrays_{FEATURE_SET}.npz` و`prep.joblib`. **المخرجات:** `models/*.joblib` الثلاثة، و`artifacts/training_log_ml{SUFFIX}.json`، والمخططات `05a_*` و`05_*_learning_curve.png`. **الزمن التقريبي:** 15–30 دقيقة.

**الخلية 1** هي الإعداد المشترك مع تعريف `FEATURE_SET = P('FEATURE_SET', 'main')` (يقبل `noproto` للدفتر 08) و`SUFFIX` المشتق منه (لاحقق `_noproto`)، و`RF_TREES = 200` و`BOOST_ROUNDS = 300` و`EARLY_STOP = 20`.

**الخلية 2** تحمّل المصفوفات من NPZ (`Xtr, ytr, Xva, yva = A['Xtr'], A['ytr'], A['Xva'], A['yva']`) وتستخرج الأصناف من `prep`، وتعرّف دالتين مساعدتين ستُستخدمان في كل الخلايا: `macro_f1(model, X, y)` و`file_mb(path)`، وتفتح قاموس `TRAIN_LOG` الذي سيستقبل سجل كل نموذج.

**الخلية 4** تدرب **Random Forest بمنهج النقاط المرجعية** (Checkpoints): بفضل `warm_start=True` يمكن إضافة أشجار جديدة تدريجياً دون إعادة تدريب، فتُدرَّب الغابة على 10 ثم 25 ثم 50 ثم 100 ثم 150 ثم 200 ثم 300 شجرة (ما لا يتجاوز `RF_TREES`)، ويُقاس `val_macro_f1` بعد كل نقطة لتوثيق منحنى الأشجار:

```python
rf_params = dict(n_estimators=10, n_jobs=-1, class_weight='balanced', random_state=RANDOM_STATE, warm_start=True)
for n in checkpoints:
    rf.set_params(n_estimators=n); rf.fit(Xtr, ytr)
    rf_curve.append({'trees': n, 'val_macro_f1': macro_f1(rf, Xva, yva), 'elapsed_s': ...})
```

ثم يُحفظ النموذج النهائي (`compress=3`) ويُسجَّل في `TRAIN_LOG['random_forest']` كل شيء: المعاملات، وزمن التدريب، والمنحنى، وF1 التدريب (على عينة 100 ألف) والتحقق، والفجوة بينهما، وأقصى عمق شجرة، وحجم الملف. النتيجة الموثقة: زمن 113.1 ثانية، F1 تحقق 0.9993، ملف 3.79 MB.

**الخلية 5** ترسم منحنى `05a_random_forest_trees_curve.png` (Macro-F1 على التحقق مقابل عدد الأشجار).

**الخلية 7** تدرب **XGBoost** بمعاملات صريحة:

```python
xgb_params = dict(n_estimators=BOOST_ROUNDS, max_depth=8, learning_rate=0.1, objective='multi:softprob',
                  eval_metric='mlogloss', early_stopping_rounds=EARLY_STOP, tree_method='hist',
                  subsample=0.9, colsample_bytree=0.9, n_jobs=-1, random_state=RANDOM_STATE)
xgb.fit(Xtr, ytr, sample_weight=sw, eval_set=[(Xtr, ytr), (Xva, yva)], verbose=50)
```

مع أوزان عينات متوازنة (`compute_sample_weight('balanced', ytr)`) وإيقاف مبكر على خسارة التحقق بلا حول بعد 20 جولة، ثم رسم منحنى الخسارة (تدريب/تحقق مع خط الجولة الفضلى) في `05_xgboost_learning_curve.png` وحفظ النموذج والسجل الكامل (الجولات المدربة 233، الجولة الفضلى **213**، أفضل خسارة تحقق، F1 التدريب والتحقق والفجوة والحجم). النتيجة الموثقة: زمن 75.6 ثانية، F1 تحقق 0.9992، ملف 2.45 MB.

**الخلية 9** تدرب **LightGBM** بمنهج مماثل مع `class_weight='balanced'` و`num_leaves=63` و`min_child_samples=20`، وتسجيل التقييم عبر ردود النداء (`lgb.record_evaluation(ev)` مع `early_stopping` و`log_evaluation(50)`)، ثم رسم `05_lightgbm_learning_curve.png` وحفظ النموذج والسجل (الجولة الفضلى **65**). النتيجة الموثقة: زمن 36.6 ثانية، F1 تحقق 0.9991، ملف 2.63 MB.

**الخلية 11** تجمع السجلات في جدول ملخص وتعرضه، وتحفظ `TRAIN_LOG` كاملاً في `artifacts/training_log_ml{SUFFIX}.json`، وتطبع قاعدة قراءة الفجوة: أقل من 0.02 تقريباً = تدريب سليم، وأكبر = مراجعة `max_depth`/`num_leaves`.

### 4.6 الدفتر `06_train_dl_models.ipynb` — تدريب نماذج التعلم العميق

**الغرض:** تدريب LSTM وCNN-1D على المصفوفات نفسها بمعاملة عادلة، مع توثيق المعمارية والزمن وزمن كل حقبة. **المدخلات:** `arrays_{FEATURE_SET}.npz` و`prep.joblib`. **المخرجات:** `models/lstm.keras` و`cnn1d.keras`، و`artifacts/training_log_dl{SUFFIX}.json`، والمخططان `06_*_epochs_curve.png`. **الزمن التقريبي:** 15–30 دقيقة.

**الخلية 1** هي الإعداد المشترك مع ضبط بذرة TensorFlow (`tf.keras.utils.set_random_seed(RANDOM_STATE)`) وطباعة حالة GPU، وتعريف `EPOCHS = 20` و`BATCH = 512` و`PATIENCE = 3`.

**الخلية 2** تحمّل المصفوفات وتعرّف `to_seq = lambda a: a.reshape(-1, a.shape[1], 1)` (إعادة تشكيل كل صف إلى «تسلسل» طوله n بميزة واحدة، وهو الشكل الذي تتوقعه طبقات Keras المتسلسلة)، وتحسب أوزان الأصناف المتوازنة بـ`compute_class_weight('balanced', ...)`.

**الخلية 3** تُعرّف المعماريتين كدالتي بناء:

```python
def build_lstm():
    return km.Sequential([layers.Input((n, 1)),
        layers.LSTM(64, return_sequences=True), layers.Dropout(0.3),
        layers.LSTM(64), layers.Dropout(0.3),
        layers.Dense(K, activation='softmax')], name='lstm')

def build_cnn():
    return km.Sequential([layers.Input((n, 1)),
        layers.Conv1D(64, 3, activation='relu', padding='same'), layers.MaxPooling1D(2),
        layers.Conv1D(128, 3, activation='relu', padding='same'), layers.GlobalMaxPooling1D(),
        layers.Dense(64, activation='relu'), layers.Dropout(0.3),
        layers.Dense(K, activation='softmax')], name='cnn1d')
```

فالـLSTM طبقتان متتاليتان (الأولى `return_sequences=True` لتُمرر تسلسلها للثانية) بإسقاط 30% بينهما، والـCNN-1D التفافان أحاديان البعد (64 ثم 128 مرشحاً بنواة 3) مع تجميع أعظمي عالمي، وكلتاهما تنتهي بطبقة `Dense(K, softmax)` للتصنيف متعدد الأصناف. كما تُعرّف الخلية صنف `EpochTimer(callbacks.Callback)` المسجل زمن كل حقبة.

**الخلية 4** تنفّذ حلقة التدريب للنموذجين معاً: تجميع بـ`Adam(1e-3)` وخسارة `sparse_categorical_crossentropy`، وتدريب بحد أقصى 20 حقبة على دفعات من 512 مع أوزان الأصناف وإيقاف مبكر على `val_loss` بصبر 3 واستعادة أفضل الأوزان (`restore_best_weights=True`)، ثم حساب F1 على عينة 100 ألف من التدريب وعلى التحقق، وحفظ النموذج `.keras`، وتسجيل كل شيء في `TRAIN_LOG` (سطور المعمارية، وعدد المعاملات، وعدد الحقب وأفضل حقبة، وزمن الحقب، والتاريخ الكامل، والفجوة، والحجم)، ثم رسم منحنىي الخسارة والدقة في `06_{name}_epochs_curve.png`. النتائج الموثقة: **LSTM** بـ50,310 معاملاً، أفضل حقبة 12، F1 تحقق 0.9510، زمن 111.4 ثانية، ملف 0.61 MB؛ **CNN-1D** بـ33,606 معاملاً، أفضل حقبة 12، F1 تحقق 0.9940، زمن 64.8 ثانية، ملف 0.42 MB.

**الخلية 5** تعرض جدول الملخص (المعاملات، الحقب، الزمن، ثانية/حقبة، F1، الفجوة) وتحفظ `artifacts/training_log_dl{SUFFIX}.json`.

### 4.7 الدفتر `07_evaluation.ipynb` — التقييم الشامل على الاختبار

**الغرض:** التقييم الكامل للنماذج الخمسة والتجميع على مجموعة الاختبار المتوازنة، ثم على التوزيع الطبيعي، ثم على TCP فقط، مع كل المقاييس والمخططات وحفظ كل شيء. **المدخلات:** `arrays_main.npz` والنماذج الخمسة و`prep.joblib`. **المخرجات:** `models/metrics.json`، و`artifacts/predictions_test.npz`، و`results_test.csv` و`results_test_natural.csv` و`results_tcp_only.csv`، وثمانية مخططات `07_*.png`. **الزمن التقريبي:** 5–10 دقائق.

**الخلية 1** الإعداد المشترك مع استيراد منظومة المقاييس الكاملة من sklearn (من `confusion_matrix` و`f1_score` إلى `roc_curve` و`precision_recall_curve` و`classification_report`)، وتعريف قاموس الأسماء `NAMES` الذي يوحّد أسماء العرض في كل المخرجات (منها `Ensemble (avg)`).

**الخلية 2** تحمّل مصفوفات `arrays_main.npz` (بما فيها `proto_te` و`proto_nat`)، وتحمّل النماذج الخمسة (الثلاثة الشجرية بـ`joblib.load` والعميقة بـ`tf.keras.models.load_model`)، وتعرّف دالة التنبؤ الموحّدة:

```python
def proba(name, X):
    if name == 'ensemble':
        return np.mean([proba(n, X) for n in models], axis=0)
    m = models[name]
    return m.predict(to_seq(X), batch_size=4096, verbose=0) if name in ('lstm', 'cnn1d') else m.predict_proba(X)
```

وهي تتعامل مع اختلافين جوهريين: النماذج الشجرية تعطي `predict_proba` مباشرة على مصفوفة ثنائية، والعميقة تحتاج إعادة تشكيل إلى تسلسل؛ و`ensemble` يُحسب متوسطاً لاحتمالات الخمسة.

**الخلية 3** تنفّذ **فحص سلامة الاحتمالات** لكل نموذج: الشكل `(5, K)`، وكل القيم منتهية، ومجموع كل صف يساوي 1 ضمن 1e-4 — وهي تأكيدات `assert` تمنع متابعة التقييم على مخرجات فاسدة.

**الخلية 5** تُعرّف دالة التقييم المحورية `evaluate(y, P)` التي تحسب بطارية كاملة: الدقة، وMacro-F1 وWeighted-F1 وMacro-Precision/Recall (كلها على الأصناف الستة)، ثم **المقاييس الثنائية** بهجوم/طبيعي المستخلصة من احتمال Normal (`y_att = (y != normal_id)`، `p_att = 1 - P[:, normal_id]`) ومنها F1 والاستدعاء والدقة الثنائية، و**FPR** (`fp/(fp+tn)`) و**FNR**، وأعداد TN/FP/FN/TP، وROC-AUC وPR-AUC عند وجود الصنفين.

**الخلية 7** تحل نموذجاً نموذجاً على الاختبار المتوازن: احتمالات دفعة واحدة، ثم **زمن تنبؤ سجل منفرد** بقياس 30 مرة (10 للتجميع) وأخذ الوسيط، ثم F1 التدريب على عينة 100 ألف لحساب الفجوة، ثم تقرير مفصل لكل صنف ومصفوفة التباس كاملة. وتطبع سطر ملخص لكل نموذج. والنتيجة الموثقة في `results_test.csv`: XGBoost الأفضل بـMacro-F1 **0.9993** وFPR 0.02%، وLSTM الأضعف بـ0.9454 وFPR 2.18%.

**الخلية 8** تعرض الجدول الرئيس، **الخلية 10** تطبع الأداء لكل نوع حركة لكل نموذج، و**الخلية 12** ترسم لكل نموذج `07_{name}_evaluation.png` (مصفوفة التباس صفّية التطبيع + منحنى ROC بمقياس symlog لإظهار أداء الفئات الصغيرة)، و**الخلية 13** ترسم `07_confusion_counts_all.png` (المصفوفات بالأعداد في شبكة 2×3)، و**الخلية 14** ترسم `07_roc_pr_all_models.png` (منحنيات ROC وPR للستة معاً).

**الخلية 16** تعيد التقييم كله على `test_natural` (237,507 سجلاً بتوزيع طبيعي 83.55%) وتعرض جدول `nat_tbl` — وهو القياس الحقيقي للإنذارات الكاذبة في الاستخدام الواقعي. **الخلية 18** تعيد التقييم على تدفقات TCP فقط (`mask = proto_te == 6`) لقياس الأداء دون تأثير البروتوكولات الأخرى. **الخلية 20** تدمج النتائج (`natural` و`tcp_only` داخل كل نموذج) وتحفظ `models/metrics.json`، وتحفظ احتمالات الاختبار كلها في `artifacts/predictions_test.npz` (بأسماء `P_<model>`)، والجداول الثلاثة CSV.

### 4.8 الدفتر `08_protocol_ablation.ipynb` — تجربة إزالة Protocol

**الغرض:** قياس أثر إزالة ميزة `Protocol` على أداء النماذج الخمسة (دراسة استئصال Ablation)، بإعادة تدريبها على المجموعة `noproto` ومقارنتها بالنتائج الأساسية. **المدخلات:** `arrays_noproto.npz` و`prep.joblib` و`metrics.json`. **المخرجات:** نماذج `*_noproto.*`، و`artifacts/ablation_metrics.json`، والمخطط `08_protocol_ablation.png` — **وهي مخرجات اختيارية** كما يلي.

**الخلية 1** الإعداد المشترك مع تعريف `RUN_DL = P('RUN_DL', 1) == 1` (وضع 0 لتجربة الشجرية فقط، أسرع) و`EPOCHS`، واستيراد كل مكتبات التدريب الثلاث.

**الخلية 2** تفحص القرار المسبق: إن لم تكن `Protocol` ضمن `prep['features']` أصلاً — وهو ما حدث فعلاً — تطبع تنبيهاً صريحاً بأن النماذج الأساسية لا تعتمد عليها مباشرة، وأن التجربة تُكمل «للتوثيق» فقط، وأن المجموعتين متطابقتان تقريباً. ثم تحمّل `arrays_noproto.npz` وتعرض مقارنة القائمتين (`features` مقابل `features_noproto`).

**الخلية 3** تُعرّف نسخة مختصرة من `evaluate` (Macro-F1 وثنائياته وAUC). **الخلية 5** تعيد تدريب النماذج الشجرية الثلاثة بالمعاملات نفسها على `noproto` وتحفظها بلاحقة `_noproto`، و**الخلية 6** تفعل المثل للنموذجين العميقين عند `RUN_DL=1` بمعماريتيهما الثابتتين نفسهما. **الخلية 8** تقيّم كل نموذج على الاختبار وTCP فقط والتوزيع الطبيعي، وتقارن بالأرقام الأساسية من `metrics.json` في جدول `abl_tbl` (بأعمدة `macroF1_with/without` و`Δ macroF1` و`natFPR_with/without`) وتحفظ `ablation_metrics.json`. **الخلية 9** ترسم المخطط المقارن وتطبع متوسط التغير.

وفي **التشغيل الموثق** جرى تنفيذ خلايا الفحص فقط (لأن المجموعتين متطابقتان حرفياً)، ولم تُنفَّذ خلايا إعادة التدريب إذ لا معنى لإعادتها على مصفوفات متطابقة؛ ولذلك لا يوجد `ablation_metrics.json` ولا مخطط `08_*` في المخرجات الفعلية، وهو ما يشرحه التقرير المولّد آلياً في الدفتر 09، ويبقى الدفتر كاملاً قابلاً للتنفيذ كاملاً لو اختلفت المجموعتان في تشغيل آخر (بعد تعديل `N_FEATURES` مثلاً).

### 4.9 الدفتر `09_comparison_and_report.ipynb` — المقارنة واختيار النموذج والتغليف

**الغرض:** تجميع كل النتائج في جدول واحد، ورسم مخططات المقارنة النهائية، وتطبيق قاعدة اختيار النموذج، وتوليد التقرير الآلي، وبناء حزمة الواجهة. **المدخلات:** كل ملفات `artifacts/` تقريباً و`models/metrics.json`. **المخرجات:** `results_table.csv`، و`model_selection.json`، والمخططات `00_models_comparison.png` و`00b_per_class_recall.png` و`00c_time_comparison.png`، و`reports/RESULTS_AUTO.md`، و`app_bundle/` كاملاً و`cybershield_app_bundle.zip`. **الزمن التقريبي:** دقيقتان.

**الخلية 1** الإعداد المشترك مع تعريف عتبتي القبول `FPR_MAX = 0.02` و`GAP_MAX = 0.02`. **الخلية 2** تحمّل كل المصادر: `metrics.json` و`eda_summary.json` و`cleaning_summary.json` و`sampling_report.json` و`feature_selection.json` وسجلي التدريب مدمجين في `tl` واحد، وتحمّل `ablation_metrics.json` إن وُجد وإلا `None` (وهذا ما يفسّر غيابه في التشغيل الموثق).

**الخلية 4** تبني **الجدول الجامع** `tbl` بإضافة أعمدة إلى نتائج الاختبار: FPR التوزيع الطبيعي ودقته، وMacro-F1 الخاصة بـTCP، وزمن التدريب من السجلات، وتحفظه في `artifacts/results_table.csv` (وهو الجدول المعروض في القسم 7 من هذا الملف).

**الخلية 6** ترسم المخطط الرئيس `00_models_comparison.png`: أعمدة مجموعة لثلاثة مقاييس جودة (Macro-F1 وF1 الثنائي والاستدعاء الثنائي)، وبجانبه أعمدة FPR على الاختبار المتوازن مع خط نقطي أسود لـFPR على التوزيع الطبيعي وخط مرجعي 2%.

**الخلية 8** تبني جدولي الاستدعاء وF1 لكل نوع حركة عبر النماذج، وترسم خريطة `00b_per_class_recall.png`، و**الخلية 9** ترسم `00c_time_comparison.png` (زمن التدريب وزمن التنبؤ للسجل المنفرد مع خط 1000 ms المرجعي).

**الخلية 11** تنفّذ **قاعدة اختيار النموذج** المعلنة مسبقاً في الخطة:

```python
ok = t5[(t5['nat_bin_fpr'] < FPR_MAX) & (t5['gap'] < GAP_MAX)]
pool = ok if len(ok) else t5
pool = pool.sort_values(['macro_f1', 'latency_ms_single_row'], ascending=[False, True])
best = pool.index[0]; runner = pool.index[1] if len(pool) > 1 else None
```

أي: يقصّ النماذج التي تخلف شرط الإنذارات الكاذبة الواقعية (< 2%) أو شرط الفجوة (< 0.02)، ثم يرتب الباقي بأعلى Macro-F1 ثم أقل زمن تنبؤ. والنتيجة الموثقة في `model_selection.json`: المستوفون أربعة (Random Forest وXGBoost وLightGBM وCNN-1D)، والمختار **XGBoost**، وحامل اللواء LightGBM بفارق **0.0009** فقط — وهو هامش ضيق يوثَّق صراحةً بدل إخفائه.

**الخلية 13** تبني **التقرير الآلي** `reports/RESULTS_AUTO.md` سطراً سطراً: دوال مساعدة (`pct` و`f4` و`md_table` لتوليد جداول Markdown)، ثم قائمة `L` من العناوين والفقرات المملوءة بالأرقام من الملفات المحمّلة، مع نص صريح يوضح أن الدفتر 08 «اقتصر على فحص اختيار الميزات وتوثيق عدم الحاجة إلى إعادة التدريب بسبب تطابق مجموعتي الميزات».

**الخلية 15** تبني **حزمة الواجهة**: تنسخ إلى `app_bundle/models/` ثمانية ملفات (`prep.joblib` و`metrics.json` و`sample_rows.csv` والنماذج الخمسة)، وثمانية مخططات (`00_models_comparison` و`00b_per_class_recall` و`07_{k}_evaluation` للنماذج الستة)، وتكتب `app_info.json` (النموذج المختار + أهمية الميزات المختارة)، ثم تضغط المجلد كله إلى `cybershield_app_bundle.zip` في جذر المشروع.

### 4.10 الدفتر `10_streamlit_app.ipynb` — واجهة العرض

**الغرض:** كتابة واجهة Streamlit وتشغيلها (على Colab عبر نفق عام أو محلياً)، واستخراج سجل DoS للاختبار. **المدخلات:** `app_bundle/` (يجب أن يكون الدفتر 09 قد نُفّذ). **المخرجات:** `app_bundle/app.py` و`app_bundle/requirements.txt`، و`dos_test_record.csv` في الجذر، والواجهة العاملة. **الزمن التقريبي:** دقيقتان.

**الخلية 1** الإعداد المشترك مع تعريف `APP_DIR = f'{PROJECT_DIR}/app_bundle'` وتأكيد `assert` وجود `models/prep.joblib` (أي أن الدفتر 09 نُفّذ)، وتثبيت Streamlit على Colab. **الخلية 2** تكتب ملف `/content/app.py` كاملاً بسحر `%%writefile` — وهو نفس ملف `app/app.py` المشروح بالتفصيل في القسم 10. **الخلية 3** تنسخ `app.py` إلى الحزمة وتكتب `requirements.txt` بثمانية أسطر (Streamlit وpandas وnumpy وscikit-learn وxgboost وlightgbm وjoblib وtensorflow-cpu).

**الخلية 5** تشغّل الواجهة على Colab: تنزيل `cloudflared`، وضبط `CS_MODELS_DIR` إلى مجلد نماذج الحزمة، وتشغيل Streamlit على المنفذ 8501 بلا واجهة (`headless`) عبر `subprocess.Popen`، ثم فتح نفق عام وطباعة رابطه. **الخلايا 6–8** لفحص السجل وإعادة فتح النفق عند الحاجة. **الخلية 9** تستخرج سجل DoS حقيقياً من `data/processed/test.parquet` (تختار عمود التصنيف تلقائياً بين `type/Label/label/attack_cat`، وتأخذ أول سجل DoS، وتحذف عمود التصنيف) وتحفظه في `dos_test_record.csv` في جذر المشروع — وهو الملف الجاهز للرفع في العرض.

---

## 5. مجلد data — البيانات الخام والوسيطة والمعالجة

يضم المجلد ثمانية ملفات (1.86 GB) موزعة على ثلاث مراحل، وكلها **قابلة لإعادة التوليد** بالدفاتر 01–03 ما عدا الملف الأصلي:

### 5.1 `data/raw/cleaned_improved_cicids2017.csv` (872.3 MB)

الملف الأصلي للتجربة: نسخة «محسّنة» من بيانات CICIDS2017 (نسخة engelen2021 المصحّحة)، بـ2,099,971 صفاً و83 عموداً (82 ميزة رقمية + عمود الوسم `Label` بـ16 فئة). مصدر كل شيء في المشروع، ولا يُعدَّل أبداً (مبدأ عدم لمس المصدر). يُستثنى من رفع GitHub لحجمه مع بديل التنزيل الموثق في الدفتر 00.

### 5.2 `data/raw/archive (1).zip` (277.7 MB)

الأرشيف المضغوط الأصلي الذي وصلت به البيانات قبل الاستخراج؛ يُحفظ كنسخة احتياطية من المصدر. يُستثنى من الرفع.

### 5.3 `data/interim/raw.parquet` (305.4 MB)

نسخة Parquet من الملف الأصلي بعد التنظيف السطحي فقط (تنظيف أسماء الأعمدات وحذف `Unnamed*` وتنظيف الوسم)؛ يولّده الدفتر 01 ليتجنب كل الدفاتر التالية قراءة الـCSV البطيئة (القراءة من Parquet أسرع وأصغر بثلث). الفرق بينه وبين `clean_full` أنه لم يُحذف منه شيء بعد.

### 5.4 `data/interim/clean_full.parquet` (272.1 MB)

النسخة النظيفة الكاملة: 1,714,949 صفاً فريداً × 84 عموداً (82 ميزة + `Label` + `type`) بعد كل خطوات الدفتر 02. هو المدخل الوحيد للدفتر 03.

### 5.5 ملفات `data/processed/` (المجموع ~133.4 MB)

أربعة ملفات Parquet نهائية من الدفتر 03، بذات أعمدة `clean_full`:

| الملف | الحجم | الصفوف | الدور |
|---|---|---|---|
| `train.parquet` | 63.4 MB | 364,000 | تدريب كل النماذج |
| `val.parquet` | 14.3 MB | 78,000 | تحقق/إيقاف مبكر أثناء التدريب |
| `test.parquet` | 14.3 MB | 78,000 | اختبار متوازن (القياس الأساسي) |
| `test_natural.parquet` | 41.4 MB | 237,507 | اختبار بالتوزيع الطبيعي (83.55% طبيعي) لقياس FPR الواقعي |

---

## 6. مجلد artifacts — مخرجات التجربة المنظمة

سبعة عشر ملفاً (52.4 MB) تسجل كل رقم ورد في التقارير. تُستثنى ملفات `*.npz` الثلاثة فقط من رفع GitHub (قابلة لإعادة التوليد) وترفع البقية كلها:

### 6.1 ملفات المرحلة الأولى (الاستكشاف والتنظيف والمعاينة والاختيار)

**`eda_summary.json`** — ملخص استكشاف الملف الأصلي: الأبعاد (2,099,971×83) والجودة (صفر مفقود/لانهائي/سالب) والتكرار (384,645 = 18.3167%) والتعارض (226) وتوزيعات الفئات والعائلات والأعمدة شبه الثابتة وعدد أزواج الارتباط فوق 0.95 وأعلى الارتباطات بالهجوم.

**`cleaning_log.csv`** — سجل خطوات التنظيف الثماني بخطوة وبأرقامها (قبل/بعد/المحذوف/النسبة/الأعمدة/توزيع الفئات بعدها)، من `normalize_names_drop_index` إلى `drop_rare_families`.

**`cleaning_summary.json`** — ملخص التنظيف: 1,714,949 صفاً نظيفاً و82 ميزة وقوائم المحذوف (فارغة) وأعداد المحذوف من التكرار (384,645) والتعارض (226) والعائلات النهائية الست.

**`label_mapping.csv`** — جدول مطابقة كل وسم أصلي بالعائلة التي دُمج فيها (مع عمود `kept` يوضح ما بقي)؛ مرجع تفسير أي وسم في البيانات.

**`sampling_report.json`** — تقرير المعاينة الكامل: الخطة لكل عائلة (المتاح/العينة/نسبة الاحتفاظ/الحصة)، والانقسامات (364,000/78,000/78,000 + 237,507)، وتوزيع كل عائلة داخل كل انقسام، ونسبة الطبيعي الحقيقية (0.8355) والإضافة إليه (159,507)، وفحص التسرب (أصفار).

**`feature_selection.json`** — اختيار الميزات: العشرون المختارة بترتيبها، وقائمة `features_noproto` (المطابقة)، و`protocol_selected: false`، والأزواج الأحد عشر المستبعدة بارتباطاتها، وخريطتا أهمية RF والمعلومات المتبادلة لكل المرشحين.

### 6.2 ملفات المرحلة الثانية (التدريب)

**`training_log_ml.json`** — سجل تدريب النماذج الشجرية الثلاثة: معاملات كل نموذج وزمنه ومنحناه (نقاط الأشجار لـRF؛ خسارة التدريب/التحقق لكل جولة لـXGBoost وLightGBM) وF1 التدريب والتحقق والفجوة والجولة/العدد المعتمد وحجم الملف.

**`training_log_dl.json`** — نظيره للنموذجين العميقين: سطور المعمارية كاملة، وعدد المعاملات (50,310 و33,606)، وأزمنة الحقب (لقائمة `epoch_times_s`)، وتاريخ الخسارة والدقة لكل حقبة، وأفضل حقبة (12 لكليهما).

### 6.3 ملفات المرحلة الثالثة (التقييم والاختيار)

**`results_test.csv`** — جدول نتائج الاختبار المتوازن للنماذج الستة (المقاييس كلها بما فيها الفجوة والزمنين). **`results_test_natural.csv`** — مثله على التوزيع الطبيعي. **`results_tcp_only.csv`** — مثله على TCP فقط. **`results_table.csv`** — الجدول الجامع النهائي (13 عموداً) الذي بُني في الدفتر 09 ويُقرأ في التقارير.

**`model_selection.json`** — قرار الاختيار الموثق: `selected: XGBoost` و`runner_up: LightGBM` والفارق 0.000913 والمستوفون الأربعة والعتبتان (0.02 و0.02) ومقياس الـFPR المعتمد (`nat_bin_fpr`).

**`environment_versions.json`** — إصدارات بيئة التشغيل كاملة (Python 3.13.18 وpandas 2.2.3 وnumpy 2.4.6 وscikit-learn 1.6.1 وxgboost 3.4.1 وlightgbm 4.6.0 وtensorflow 2.21.0) وحالة GPU؛ يُحفظ تلقائياً من الدفتر 00 لقابلية تكرار التجربة.

### 6.4 ملفات المصفوفات (NPZ)

**`arrays_main.npz`** (22.7 MB) — مصفوفات NumPy المضغوطة للمجموعة الأساسية: `Xtr/ytr/Xva/yva/Xte/yte/Xnat/ynat` بعد مسار (log1p + تقسيم معياري) بصيغة `float32`، و`proto_te/proto_nat`. **`arrays_noproto.npz`** (22.7 MB) — نظيرته للمجموعة الثانية (متطابقة في التشغيل الموثق). **`predictions_test.npz`** (6.9 MB) — وسوم الاختبار واحتمالات النماذج الستة كلها (`P_random_forest` ... `P_ensemble`)، وهي التي تسمح بإعادة حساب أي مقياس أو رسم أي منحنى دون إعادة تشغيل النماذج.

> **ملاحظة توثيقية:** لا يوجد `ablation_metrics.json` في المخرجات الفعلية لأن الدفتر 08 — كما شرحنا — نُفّذ في وضع الفحص فقط لتطابق مجموعتي الميزات، والدفتَان 08 و09 مصممتان بحيث يكون الملف اختيارياً (`os.path.exists` قبل التحميل).

---

## 7. مجلد models — النماذج المدربة

ثمانية ملفات (9.9 MB) تُنتجها الدفاتر 04–07 وتستهلكها الدفاتر 07–10 والواجهة:

| الملف | الحجم | المحتوى |
|---|---|---|
| `prep.joblib` | ~0.1 MB | قاموس المعالجة الشامل: الميزات العشرون، والمقياسان، ووسوم المعالجة، ووسائط الميزات وحدودها في التدريب، والأصناف و`normal_id` والبذرة — **عماد اتساق المعالجة بين التدريب والواجهة** |
| `random_forest.joblib` | 3.79 MB | غابة 200 شجرة (class_weight متوازنة، warm_start موثق) — يولّده الدفتر 05 |
| `xgboost.joblib` | 2.45 MB | **النموذج المختار**: 213 جولة (إيقاف مبكر من 300) بمعاملات الفقرة 4.5 |
| `lightgbm.joblib` | 2.63 MB | 65 جولة (إيقاف مبكر) — حامل لواء الاختيار |
| `lstm.keras` | 0.61 MB | شبكة LSTM بطبقتين (50,310 معاملات) — يولّده الدفتر 06 |
| `cnn1d.keras` | 0.42 MB | شبكة CNN-1D (33,606 معاملات) |
| `metrics.json` | ~0.1 MB | كل مقاييس التقييم للنماذج الستة على المجموعات الثلاث (اختبار/طبيعي/TCP) مع تقرير كل صنف ومصفوفات التباس — تقرأه الواجهة والتقارير |
| `sample_rows.csv` | ~0.02 MB | 30 عينة كحد أقصى لكل عائلة من الاختبار (بعمود النوع) لوضع «عينة جاهزة» في الواجهة |

وتجدر الإشارة إلى أن نسخة النماذج هذه هي التي تُنسخ إلى `app_bundle/models/` في الدفتر 09، وأن ملفات `*_noproto.*` غير موجودة لأن إعادة تدريب الدفتر 08 لم تكن ضرورية (تطابق المجموعتين).

### 7.1 جدول النتائج الموثقة في `results_table.csv`

| النموذج | Macro-F1 | Accuracy | F1 ثنائي | Recall ثنائي | FPR | ROC-AUC | فجوة | زمن سجل (ms) | FPR طبيعي | زمن تدريب (ث) |
|---|---|---|---|---|---|---|---|---|---|---|
| Random Forest | 0.9983 | 0.9998 | 0.9998 | 0.9998 | 0.0002 | 1.0000 | 0.0017 | 45.73 | 0.0001 | 113.1 |
| **XGBoost** | **0.9993** | 0.9999 | 0.9999 | 1.0000 | 0.0002 | 1.0000 | 0.0005 | 0.71 | 0.0002 | 75.6 |
| LightGBM | 0.9984 | 0.9998 | 0.9998 | 0.9999 | 0.0003 | 1.0000 | 0.0015 | 4.00 | 0.0002 | 36.6 |
| LSTM | 0.9454 | 0.9882 | 0.9882 | 0.9980 | 0.0218 | 0.9996 | -0.0010 | 125.88 | 0.0205 | 111.4 |
| CNN-1D | 0.9901 | 0.9987 | 0.9988 | 0.9995 | 0.0020 | 1.0000 | 0.0043 | 81.22 | 0.0017 | 64.8 |
| Ensemble (avg) | 0.9991 | 0.9998 | 0.9998 | 0.9999 | 0.0003 | 1.0000 | 0.0009 | 221.94 | 0.0002 | — |

---

## 8. مجلد plots — المخططات

اثنان وعشرون مخططاً PNG بدقة 300 DPI (11 MB إجمالاً) موزعة على مراحل الخط، وكلها مُضمّنة ومحللة في `TRAINING_REPORT.md`:

| # | الملف | المحتوى | الدفتر المنتج |
|---|---|---|---|
| 1 | `01a_class_distribution_original.png` | توزيع فئات الملف الأصلي (لوغاريتمي) + دائرة طبيعي/هجمات | 01 |
| 2 | `01b_correlation_heatmap.png` | خريطة ارتباطات كل الميزات الرقمية (عينة 200 ألف) | 01 |
| 3 | `02_cleaning_steps_and_families.png` | مسار الصفوف عبر خطوات التنظيف + توزيع العائلات النظيفة | 02 |
| 4 | `03_sample_and_split.png` | خطة العينة لكل عائلة + التقسيم الطبقي 70/15/15 | 03 |
| 5 | `04a_feature_importance_selection.png` | أهمية أعلى 30 ميزة (الأزرق مختار) + ارتباطات المختارة | 04 |
| 6 | `04b_top_features_by_type.png` | توزيع أعلى 6 ميزات مشروطة بكل نوع حركة | 04 |
| 7 | `05a_random_forest_trees_curve.png` | منحنى Macro-F1 على التحقق مقابل عدد الأشجار | 05 |
| 8 | `05_xgboost_learning_curve.png` | خسارة التدريب/التحقق عبر الجولات مع الجولة الفضلى | 05 |
| 9 | `05_lightgbm_learning_curve.png` | مثلها لـLightGBM | 05 |
| 10 | `06_lstm_epochs_curve.png` | منحنيا الخسارة والدقة عبر الحقب (تدريب/تحقق) | 06 |
| 11 | `06_cnn1d_epochs_curve.png` | مثلها لـCNN-1D | 06 |
| 12–17 | `07_{model}_evaluation.png` (ستة) | لكل نموذج: مصفوفة التباس المطبّعة + منحنى ROC (symlog) | 07 |
| 18 | `07_confusion_counts_all.png` | مصفوفات التباس بالأعداد للنماذج الستة (شبكة 2×3) | 07 |
| 19 | `07_roc_pr_all_models.png` | منحنيات ROC وPR للنماذج الستة معاً | 07 |
| 20 | `00_models_comparison.png` | المقارنة النهائية: الجودة + FPR (مع خط الطبيعي و2%) | 09 |
| 21 | `00b_per_class_recall.png` | خريطة استدعاء كل نوع حركة عبر النماذج | 09 |
| 22 | `00c_time_comparison.png` | زمن التدريب وزمن التنبؤ للسجل (مع خط 1000 ms) | 09 |

أما `plots.rar` (4.98 MB) فهو أرشيف مضغوط للمخططات أنشئ يدوياً للتوزيع؛ يُستثنى من رفع GitHub لأن الصور الأصلية مرفوعة مباشرة.

---

## 9. مجلد docs — وثائق التصميم

اثنتا عشرة وثيقة Markdown تشرح التصميم نظرياً وتوثق قراراته، مرقمة بموازاة ترقيم الدفاتر تقريباً:

| الملف | المحتوى |
|---|---|
| `00_colab_runbook.md` | دليل التشغيل على Colab: ترتيب الدفاتر وأزمنة كل منها وإعداداته ومتطلباته |
| `01_dataset_and_exploration.md` | توثيق مصدر البيانات وبنية CICIDS2017 وخصائصه ونتائج الاستكشاف الأولي |
| `02_cleaning_and_labeling.md` | منهجية التنظيف وخطواته وسياسة الدمج في العائلات وقرار الاستبعاد (Infiltration/Heartbleed) |
| `03_sampling_and_split.md` | مبررات خطة المعاينة (السقف 150 ألفاً، الحد الأدنى 200 ألف طبيعي) والتقسيم الطبقي ومجموعة التوزيع الطبيعي |
| `04_feature_selection_and_preprocessing.md` | منهجية الاختيار بمقياسين + فلترة الارتباط ومسار المعالجة (log1p/تقسيم معياري) |
| `05_ml_models_training.md` | خلفية Random Forest وXGBoost وLightGBM ومعاملاتها ومبررات الإيقاف المبكر |
| `06_dl_models_training.md` | خلفية LSTM وCNN-1D ومعماريتيهما وقرارات التدريب (دفعات/صبر/أوزان أصناف) |
| `07_evaluation_metrics.md` | تعريف كل مقياس مستخدم (Macro-F1 وFPR وAUC وغيرها) وتفسيره وحدوده |
| `08_protocol_ablation.md` | تصميم تجربة إزالة Protocol وفرضيتها وحدود تعميمها |
| `09_comparison_and_selection.md` | قاعدة اختيار النموذج (FPR<2% وفجوة<0.02 ثم أعلى Macro-F1 وأقل زمن) |
| `10_web_app.md` | توصيف الواجهة وسيناريوهاتها الثلاثة وأمانها وحدودها |
| `11_glossary_and_faq.md` | معجم المصطلحات والأسئلة الشائعة (مثل الفرق بين Precision وRecall وFPR) |

وتُقرأ هذه الوثائق كمرجع نظري مساند للدفاتر: فكل ما تفعله الشيفرة موثق مسبقاً فيه، وكل رقم فيها مستند إلى `artifacts/`.

---

## 10. مجلد app — واجهة Streamlit وشرح شفرتها

يضم المجلد نسخة الواجهة المحلية الجاهزة للتوزيع عبر المستودع: `app.py` (205 أسطراً) و`requirements.txt` (ثمانية أسطر). والواجهة نفسها هي التي يكتبها الدفتر 10 بسحر `%%writefile` وينسخها الدفتر 09 إلى الحزمة، فالنسختان متطابقتان.

### 10.1 بنية `app.py` العامة

يبدأ الملف بسلسلة توثيق (Docstring) تشرح الغرض وطريقة التشغيل المحلي واعتماده على مجلد `models/` المجاور (الذي تولّده الحزمة)، ثم يستورد المكتبات، ثم يعرّف ثلاث طبقات: **طبقة البيانات** (`load_all` و`transform` و`predict` و`verdict`)، و**طبقة العرض** (الشريط الجانبي وثلاث صفحات)، ثم يصل بينهما عند التفاعل.

### 10.2 المسار والقواميس

```python
D = os.environ.get('CS_MODELS_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models'))
NAMES = {'random_forest': 'Random Forest', 'xgboost': 'XGBoost', 'lightgbm': 'LightGBM',
         'lstm': 'LSTM', 'cnn1d': 'CNN-1D', 'ensemble': 'Ensemble (avg)'}
KIND = {...}   # نوع كل نموذج: تعلم آلة / تعلم عميق / تجميع
AR_TYPE = {...}  # ترجمة أسماء العائلات إلى العربية للعرض
```

فالمسار `D` يُقرأ من متغير البيئة `CS_MODELS_DIR` إن وُجد، وإلا يُعتمد مجلد `models/` المجاور لملف الشيفرة — وهذا هو مفتاح مرونة التشغيل: نفس الملف يعمل داخل الحزمة (حيث `models/` مجاور) وفي أي مكان آخر بضبط المتغير.

### 10.3 دوال المعالجة والتنبؤ والقرار

**دالة `load_all()`** المزينة بـ`@st.cache_resource` (فتُنفَّذ مرة واحدة لكل جلسة لا مع كل تفاعل) تحمّل كل شيء: `prep.joblib`، والنماذج الشجرية الثلاثة، والنموذجين العميقين داخل `try/except ImportError` (فالواجهة تعمل بالنماذج الشجرية وحدها إن لم يُثبَّت TensorFlow)، ثم `metrics.json` و`sample_rows.csv` و`app_info.json` (اختياري).

**دالة `transform(df)`** تعيد إنتاج مسار المعالجة نفسه المستخدم في التدريب حرفياً: `np.log1p(np.clip(x, 0, None))` ثم `scaler.transform` ثم `float32` — وهي الضمانة الجوهرية لعدم انحراف توزيع المدخلات بين التدريب والاستدلال.

**دالة `predict(df, names)`** تمرر المصفوفة المعالجة على كل نموذج مختار وتُرجع قاموساً من متجهات الاحتمالات، مع تفريع النوعين: العميق يُعاد تشكيل مدخله إلى تسلسل `(n, features, 1)` والشجري يستخدم `predict_proba`.

**دالة `verdict(p, thr)`** تحوّل متجه الاحتمالات إلى قرار:

```python
def verdict(p, thr):
    p_att = 1 - p[normal_id]
    if p_att >= thr:
        q = p.copy(); q[normal_id] = -1
        k = int(np.argmax(q))
        return False, classes[k], float(p_att)
    return True, 'Normal', float(1 - p_att)
```

فالقرار الثنائي مشتق من احتمال الطبيعي (احتمال الهجوم = 1 − P(Normal))، ونوع الهجوم أعلى صنف هجومي (بعد استبعاد Normal من المنافسة)، والثقة قيمة احتمال الهجوم. وهذه هي القاعدة نفسها المعتمدة في التقييم (العتبة 0.5 الافتراضية قابلة للتعديل من الشريط الجانبي).

### 10.4 الشريط الجانبي والصفحات

**الشريط الجانبي** يعرض عنوان النظام ومبدّل الصفحات (النماذج ونتائجها / اختبار حركة جديدة / عن المشروع) وقسم «إعدادات المشرف» وفيه منزلق عتبة الهجوم (0.05–0.95 بخطوة 0.05) وتسميتان توضيحيتان: النموذج المختار في التجربة والنماذج المحمّلة فعلاً.

**الصفحة الأولى «النماذج ونتائجها»** تبني جدولاً من `metrics.json` (Macro-F1 وAccuracy وF1/Recall الثنائيان وFPR وROC-AUC وFPR التوزيع الطبيعي والفجوة وزمن السجل) مع تظليل أفضل قيمة، وتعرض مخططي المقارنة، ثم منتقي نموذج يعرض تفاصيله: جدول الأداء لكل نوع حركة ومصفوفة التباس ومخططه الخاص ورسم أهمية الميزات من `app_info.json`.

**الصفحة الثانية «اختبار حركة جديدة»** تدعم ثلاثة أوضاع إدخال: **عينة جاهزة** (من `sample_rows.csv` مع إظهار النوع الحقيقي قبل التحليل)، و**إدخال يدوي** (20 حقل رقمي افتراضية بوسائط التدريب)، و**رفع ملف CSV** (مع التحقق من الأعمدة الناقصة والتعويض بوسائط التدريب للقيم غير الصالحة، وتحليل كل الصفوف وإضافة قرارات كل نموذج والقرار النهائي والثقة، وزر تنزيل النتائج). ثم زر «تحليل» يعرض جدول نتائج النماذج، والقرار النهائي بمتوسط الاحتمالات، وزمن التنبؤ، ورسم احتمال كل نوع حركة.

**الصفحة الثالثة «عن المشروع»** تعرض ملخصاً نصياً للنظام وقائمة الميزات والعائلات، مع تنبيه صريح بأن الإدخال اليدوي قد ينتج تركيبات غير واقعية.

### 10.5 `app/requirements.txt`

```
streamlit>=1.50
pandas>=2.0
numpy>=1.26
scikit-learn>=1.4
xgboost>=2.0
lightgbm>=4.0
joblib>=1.3
tensorflow-cpu>=2.15   # احذف هذا السطر لتشغيل النماذج الشجرية فقط
```

حدود دنيا موسّعة عمداً لتشغيل الواجهة على أوسع طيف من البيئات، مع ملاحظة أن حذف سطر TensorFlow يجعل الواجهة تعمل بالنماذج الشجرية الثلاثة فقط (وهو ما تدعمه `load_all` صراحةً عبر `try/except ImportError`).

---

## 11. مجلدا app_bundle وreports

### 11.1 `app_bundle/` — حزمة الواجهة المستقلة

يولّدها الدفتر 09 (وتُنسخ إليه `app.py` و`requirements.txt` من الدفتر 10) ليكون مجلداً مكتفياً بذاته يُضغط لاحقاً إلى `cybershield_app_bundle.zip`. بنيته:

```
app_bundle/
├── app.py                    → نسخة الواجهة (مطابقة لـapp/app.py)
├── requirements.txt          → المتطلبات الثمانية
└── models/                   → كل ما تحتاجه الواجهة
    ├── prep.joblib           → المعالجة (الميزات والمقياس والأصناف)
    ├── metrics.json          → مقاييس النماذج الستة (تقرأها الصفحة الأولى)
    ├── sample_rows.csv       → عينات «جاهزة» للاختبار
    ├── app_info.json         → النموذج المختار + أهمية الميزات (يكتبه الدفتر 09)
    ├── random_forest.joblib / xgboost.joblib / lightgbm.joblib
    ├── lstm.keras / cnn1d.keras
    └── 8 مخططات PNG          → مقارنة النماذج + تقييم كل نموذج (تُعرض في الواجهة)
```

والغرض منها أن يعمل العرض التوضيحي من لابتوب دون Colab ودون المشروع كله: فك ضغط + تثبيت المتطلبات + `streamlit run app.py`.

### 11.2 `reports/RESULTS_AUTO.md`

التقرير الآلي الذي يبنيه الدفتر 09 خليةً 13 من الملفات المحمّلة لا من نصوص جاهزة: أقسام مرقمة (البيانات، والميزات، والتدريب، ونتائج الاختبار مع جدولي Recall وF1 لكل نوع، والتوزيع الطبيعي وTCP، واختيار النموذج، وقائمة المخططات)، وميزته أنه يتجدد تلقائياً عند كل إعادة تشغيل للخط كله.

---

## 12. التقرير التشغيلي

### 12.1 المتطلبات

**على Google Colab (البيئة الموثقة):** حساب Google ومساحة على Drive تكفي المشروع مع بياناته (يبلغ المطلوب على Drive نحو 2 GB)، ومُشغّل GPU (يُنصح بـT4: `Runtime → Change runtime type → T4 GPU`)، ومتصفح فقط. كل تثبيت المكتبات يتم داخل الدفتر 00.

**على جهاز محلي (بديل):** Python 3.10+ ونحو 8 GB ذاكرة (يوصى 16 GB لقراءة الملف الكامل)، والمكتبات بسخن إصدارات `artifacts/environment_versions.json` (pandas وnumpy وscikit-learn وxgboost وlightgbm وtensorflow وmatplotlib وseaborn وpyarrow)، وGPU اختياري (بلا GPU يعمل الخط كله لكن أبطأ في الدفترين 05 و06).

### 12.2 التشغيل على Colab خطوة بخطوة

1. **ارفع مجلد المشروع كاملاً إلى Drive** (أو استنسخه من GitHub بعد نشره؛ وإن استنسخته فسيتطلب رفع مجلد `data/raw/` يدوياً لأنه مستثنى من المستودع، والخيار الأسرع أن ترفع المجلد كاملاً من نسخة العمل الحالية). المسار الناتج يجب أن يكون `MyDrive/CyberShield/` بمحتوى الشجرة المعروضة في القسم 1.
2. **افتح الدفتر 00 في Colab** (رفعه من Drive أو من `File → Upload notebook`) واختر مُشغّل GPU، ثم شغّل خلاياه بالترتيب؛ سيتركب Drive تلقائياً وتُثبَّت المكتبات وتُطبع شجرة المشروع والتحقق من وجود ملف البيانات (يجب أن تظهر ✅ مع حجم 872.3 MB).
3. **شغّل الدفاتر بالترتيب 01 → 10**، كل دفتر بخلاياه كاملة من أوله إلى آخره. لا تحذف أي مخرجات بين الدفاتر؛ فكل دفتر يقرأ مخرجات سابقه. اتبع جدول الأزمنة في 12.6.
4. **بعد الدفتر 09** تحقق من ظهور `app_bundle/models/prep.joblib` و`cybershield_app_bundle.zip`؛ وبعد الدفتر 10 ستكون الواجهة تعمل عبر رابط النفق العام (خلايا 5–8) ويكون `dos_test_record.csv` جاهزاً في الجذر.
5. **احفظ نسخة من المخرجات** (مجلدات `artifacts/` و`models/` و`plots/` و`reports/`) قبل إغلاق الجلسة إن كنت تعمل على نسخة غير Drive.

### 12.3 التشغيل المحلي

1. ثبّت المتطلبات (بالإصدارات الموثقة في `environment_versions.json`)، وثبّت Jupyter إن لم يكن.
2. عيّن متغيرات البيئة للإعدادات المطلوبة (أو اترك الافتراضي): في PowerShell مثلًا `$env:CS_PROJECT_DIR = "D:\Tecjno-Injaz\CyberShield"` ثم شغّل الدفاتر بـ`jupyter nbconvert --execute --to notebook --inplace 01_*.ipynb` أو من واجهة Jupyter.
3. شغّل الدفاتر بالترتيب نفسه؛ ستعمل كل الخلايا لأن خلية الإعداد تتجاهل غياب `google.colab` (`IN_COLAB=False`) لأنك تثبت المتطلبات بنفسك، وتعمل `!pip` الشرطية داخل الدفتر 00 فقط (`if IN_COLAB:`) لأنها لا تُنفَّذ محلياً (محلياً تثبت أنت المكتبات يدوياً).
4. بعد الدفتر 09 اضبط `CS_MODELS_DIR` إلى مسار `models/` إن شغلت الواجهة من `app/` (انظر 12.4).

### 12.4 تشغيل الواجهة محلياً

الواجهة تبحث عن مجلد `models/` بجانب `app.py` تلقائياً، أو في مسار `CS_MODELS_DIR`:

- **من الحزمة (الأسهل):** فك ضغط `cybershield_app_bundle.zip` ثم من داخل المجلد الناتج: `pip install -r requirements.txt` ثم `streamlit run app.py`. كل شيء مكتفٍ بذاته (النماذج والمقاييس والصور والعينات داخل `models/`).
- **من مجلد `app/`:** ثبت المتطلبات نفسها ثم عيّن `CS_MODELS_DIR` إلى مجلد `models/` الرئيسي، مثل: `$env:CS_MODELS_DIR = "D:\Tecjno-Injaz\CyberShield\models"` ثم `streamlit run app.py` من مجلد `app/`.
- **على Colab:** يشغّلها الدفتر 10 عبر نفق `cloudflared` ويعطي رابطاً عاماً مؤقتاً (الخلايا 5–8).

وللاختبار السريع في الواجهة: اختر صفحة «اختبار حركة جديدة» ثم وضع «رفع ملف CSV» وارفع `dos_test_record.csv` من جذر المشروع؛ ستظهر النتيجة هجوماً من نوع DoS عبر كل النماذج مع القرار النهائي.

### 12.5 جدول إعدادات التشغيل (متغيرات `CS_`)

كل إعداد يُقرأ بدالة `P()` من متغير بيئة اسمه `CS_<name>`؛ الجدول يجمعها كلها:

| الإعداد | الافتراضي | الدور | الدفتر |
|---|---|---|---|
| `CS_PROJECT_DIR` | `/content/drive/MyDrive/CyberShield` | جذر المشروع (غيّره للتشغيل المحلي) | كل الدفاتر |
| `CS_RAW_CSV` | `<PROJECT_DIR>/data/raw/cleaned_improved_cicids2017.csv` | مسار الملف الأصلي | 00، 01 |
| `CS_SAMPLE_CORR` | 200000 | حجم عينة حساب الارتباطات | 01 |
| `CS_MIN_FAMILY` | 500 | الحد الأدنى لعائلة تبقى | 02 |
| `CS_TARGET_TOTAL` | 520000 | الحجم المستهدف للعينة | 03 |
| `CS_MIN_TOTAL` | 500000 | شرط «أكثر من 500 ألف» | 03 |
| `CS_ATTACK_CAP` | 150000 | سقف كل عائلة هجوم | 03 |
| `CS_NORMAL_MIN` | 200000 | أقل عدد للطبيعي | 03 |
| `CS_N_FEATURES` | 20 | عدد الميزات المختارة | 04 |
| `CS_RF_SUBSAMPLE` | 150000 | عينة أهمية RF | 04 |
| `CS_MI_SUBSAMPLE` | 60000 | عينة المعلومات المتبادلة | 04 |
| `CS_FEATURE_SET` | `main` | `main` أو `noproto` (للدفتر 08) | 05، 06 |
| `CS_RF_TREES` | 200 | عدد أشجار RF | 05، 08 |
| `CS_BOOST_ROUNDS` | 300 | سقف جولات التعزيز | 05، 08 |
| `CS_EPOCHS` | 20 | سقف الحقب (تعلم عميق) | 06، 08 |
| `CS_RUN_DL` | 1 | 0 = تجربة الشجرية فقط في الدفتر 08 | 08 |
| `CS_MODELS_DIR` | `<مجلد app.py>/models` | مسار نماذج الواجهة | الواجهة |

### 12.6 جدول أزمنة التشغيل

أزمنة Colab بكرت T4 (تقديرية؛ تتغير بتوفر المعالج والشبكة):

| الدفتر | الزمن التقريبي | أطول خطوة |
|---|------|
| 00 الإعداد | ~2 دقيقة | تثبيت المكتبات |
| 01 الاستكشاف | 10–15 دقيقة | قراءة CSV + مصفوفة الارتباط |
| 02 التنظيف | 5–10 دقائق | حذف التكرار على 2.1 مليون صف |
| 03 المعاينة | 3–5 دقائق | فحص التسرب بالبصمات |
| 04 الميزات | 5–10 دقائق | تدريب RF الأولي على 150 ألف |
| 05 نماذج ML | 15–30 دقيقة | تدريب XGBoost (~76 ث) وRF (~113 ث) |
| 06 نماذج DL | 15–30 دقيقة | تدريب LSTM (~111 ث) وCNN (~65 ث) |
| 07 التقييم | 5–10 دقيقة | تنبؤ التجميع على 237 ألف سجل |
| 08 الاستئصال | 20–40 دقيقة (كاملاً) / دقيقة واحدة (وضع الفحص) | إعادة تدريب الخمسة |
| 09 المقارنة | ~2 دقيقة | ضغط الحزمة |
| 10 الواجهة | ~2 دقيقة | تنزيل cloudflared |

### 12.7 الأخطاء الشائعة وحلولها

| الخطأ / الرسالة | السبب | الحل |
|---|---|---|
| «❌ الملف غير موجود. ارفعه إلى: ...» (الدفتر 00) | مجلد `data/raw/` غير موجود أو اسم الملف مختلف | ارفع الملف بالاسم والمسار المطلوبين، أو استخدم بديل `idsdata` المطبوع مع الرسالة |
| «العينة ... ليست أكبر من 500000: ارفع ATTACK_CAP أو NORMAL_MIN» | تعارض إعدادات العينة | ارفع `CS_ATTACK_CAP` أو `CS_NORMAL_MIN` كما تنص الرسالة |
| «الخطوة ... حذفت X% (> 10%). راجعها...» | خطوة حذف تجاوزت حد الأمان | تدخل يدوي: راجع الخطوة؛ إن كان الحذف مبرراً فأضف اسمها إلى `REVIEWED_BIG_STEPS` ووثّق السبب |
| «يوجد تسرّب بين المجموعات!» | تقاطع بصمات بين train/val/test | لا ينبغي أن يحدث بالذرة الموحّدة؛ أعد تشغيل الدفاتر 03 و04 من الصفر |
| «شغّل الدفتر 09 أولاً لتجهيز app_bundle» | محاولة تشغيل الدفتر 10 قبل 09 | شغّل الدفتر 09 (خلية التغليف) قبل الدفتر 10 |
| نفاد الذاكرة (OOM) في 01/02 | قراءة كامل الملف على ذاكرة محدودة | على Colab استخدم T4/ذاكرة عالية؛ محلياً أضف RAM أو استخدم عينة أصغر عبر `CS_SAMPLE_CORR` |
| بطء شديد في 05/06 | تشغيل بلا GPU | فعّل GPU من إعدادات المُشغّل (`Runtime → T4 GPU`) |
| «أعمدة ناقصة: ...» في الواجهة | رفع ملف CSV خالٍ من بعض الأعمدة العشرين | أضف الأعمدة الناقصة أو استخدم `dos_test_record.csv` الجاهز |
| فشل تنزيل `cloudflared` أو النفق | مشكلة شبكة أو إقفال المنفذ | أعد تشغيل خلية النفق (الخلية 8 من الدفتر 10)، أو شغّل الواجهة محلياً من الحزمة |

### 12.8 النشر على GitHub (توثيق لا تنفيذ)

أُعد المشروع للنشر عبر `.gitignore` المشروح في القسم 2.7، بحيث يُرفع الشيفرة والنماذج والمخططات والتقارير (نحو 19 MB) دون البيانات (1.86 GB) ولا ملفات NPZ (52 MB) ولا الحزم الثانوية. يُضاف وصف المستودع (About) والمواضيع (Topics) كما ورد في الجدول المعد سابقاً، ويبقى `data/README.md` ظاهراً لشرح استعادة البيانات. خطوات Git نفسها (init/add/commit/push) يكتبها المستخدم بنفسه بالأوامر المعيارية بعد مراجعة `.gitignore` ومراجعة قائمة الملفات المراد رفعها.

### 12.9 خلاصة تشغيلية

المشروع خط أنابيب متسلسل متكرر الاستقرار: دفتر واحد للإعداد، وثلاثة لتحضير البيانات (استكشاف وتنظيف ومعاينة)، وواحد للميزات والمعالجة، واثنان للتدريب، وثلاثة للتقييم والمقارنة والتغليف، وواحد للواجهة. تُشغَّل الدفاتر بالترتيب 00→10 على Colab بكرت GPU، أو محلياً بضبط متغيرات `CS_`، وتُنتج في النهاية نماذج خمسة وتجميعاً مع مقاييس كاملة ومخططات وتقارير آلية وحزمة واجهة جاهزة، ويُختار XGBoost نموذجاً تشغيلياً بفارق 0.0009 عن LightGBM بعد استيفاء كل معايير النجاح.

---

*نهاية المرجع — جميع الأرقام أعلاه من `artifacts/` و`models/metrics.json` الناتجة عن التشغيل الفعلي للتجربة، وجميع مقتطفات الشيفرة من ملفات المشروع نفسها.*

