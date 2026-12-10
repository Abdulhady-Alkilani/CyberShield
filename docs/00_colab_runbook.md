# 00 — دليل التشغيل على Google Colab

## قبل البدء
1. أنشئ في Google Drive المجلد `MyDrive/CyberShield/data/raw/` وارفع إليه `cleaned_improved_cicids2017.csv`.
2. ارفع دفاتر مجلد `notebooks/` إلى Drive (أو افتحها مباشرة من Colab: File ← Upload notebook).
3. في كل دفتر: `Runtime ← Change runtime type ← T4 GPU` (ضروري للدفترين 06 و08، ومفيد لغيرهما).

## ترتيب التشغيل
| الدفتر | يقرأ | يكتب | الزمن التقريبي |
| --- | --- | --- | --- |
| 00 | — | `environment_versions.json` | 2 د |
| 01 | الملف الأصلي | `raw.parquet`، `eda_summary.json` | 10–15 د |
| 02 | `raw.parquet` | `clean_full.parquet`، سجل التنظيف | 5–10 د |
| 03 | `clean_full.parquet` | train/val/test/test_natural | 3–5 د |
| 04 | train/val/test | `prep.joblib`، `arrays_*.npz` | 5–10 د |
| 05 | `arrays_main.npz` | RF/XGB/LGBM | 15–30 د |
| 06 | `arrays_main.npz` | LSTM/CNN-1D | 15–30 د |
| 07 | النماذج + المصفوفات | `metrics.json` | 5–10 د |
| 08 | `arrays_noproto.npz` | `ablation_metrics.json` | 20–40 د |
| 09 | كل JSON | `RESULTS_AUTO.md`، حزمة الواجهة | 2 د |
| 10 | حزمة الواجهة | رابط الواجهة | 2 د |

كل دفتر يبدأ بخلية الإعداد نفسها؛ شغّلها أولاً دائماً (تطلب إذن الوصول إلى Drive).

## إعدادات يمكن تعديلها
| الإعداد | الدفتر | الافتراضي | متى تغيّره |
| --- | --- | --- | --- |
| `PROJECT_DIR` | الكل | `/content/drive/MyDrive/CyberShield` | إن وضعت المجلد في مكان آخر |
| `MIN_FAMILY_RECORDS` | 02 | 500 | 100 للإبقاء على Web Attack (مع ذكر عدم الاستقرار) |
| `INFILTRATION_PORTSCAN_AS` | 02 | `'PortScan'` | `'EXCLUDED'` لاستبعادها |
| `TARGET_TOTAL` | 03 | 520,000 | لتكبير العينة أو تصغيرها (يجب > 500,000) |
| `ATTACK_CAP` | 03 | 150,000 | سقف كل عائلة هجوم |
| `NORMAL_MIN` | 03 | 200,000 | أقل عدد للطبيعي |
| `N_FEATURES` | 04 | 20 | بين 15 و20 |
| `RUN_DL` | 08 | 1 | 0 لتسريع تجربة Protocol |

## مشاكل شائعة وحلولها
| المشكلة | الحل |
| --- | --- |
| `RuntimeError: الخطوة ... حذفت > 10%` | راجع الخطوة؛ إن كان مبرراً أضف اسمها إلى `REVIEWED_BIG_STEPS` ووثّق السبب |
| نفاد الذاكرة (الجلسة تعيد التشغيل) | أعد تشغيل الدفتر نفسه فقط؛ مخرجات ما قبله محفوظة. في 01 يمكن تقليل `SAMPLE_CORR` |
| `AssertionError: العينة ليست أكبر من 500,000` | ارفع `ATTACK_CAP` أو `NORMAL_MIN` |
| لا يظهر GPU | Runtime ← Change runtime type ← T4؛ إن نفدت حصة GPU يعمل الدفتر 06 على CPU لكن أبطأ |
| الواجهة محلياً لا تحمّل النماذج | ثبّت نفس إصدارات scikit-learn/xgboost/lightgbm من `environment_versions.json` |
| رابط cloudflared لا يظهر | انتظر 20–30 ثانية؛ أو راجع `/content/streamlit.log` |

## كيف اختُبرت الدفاتر
شُغّلت الدفاتر 00–09 كاملة بلا أخطاء على ملف تجريبي مولّد بالبنية نفسها (أسماء الأعمدة والوسوم الـ16، عمود فهرس، قيم لانهائية، تكرار، أعمدة ثابتة ومتطابقة)، واختُبرت الواجهة بصفحاتها الثلاث. **الأرقام الحقيقية تظهر فقط عند التشغيل على الملف الأصلي في Colab.**
