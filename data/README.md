# مجلد البيانات — Data Folder

هذا المجلد **فارغ عمداً على GitHub** لأن ملفات البيانات ضخمة (1.86 GB) وتتجاوز حد GitHub للملف الواحد (100 MB). تُعاد توليد محتوياته بالكامل عبر تشغيل الدفاتر بالترتيب `00 → 04` على Google Colab.

## البنية المطلوبة على Google Drive

```
MyDrive/CyberShield/data/
├── raw/cleaned_improved_cicids2017.csv     ← يُرفع يدوياً (872 MB)
├── interim/raw.parquet, clean_full.parquet  ← يولّدها الدفتر 01 و02
└── processed/train|val|test|test_natural.parquet  ← يولّدها الدفتر 03
```

## كيف تحصل على ملف البيانات الأصلي؟

1. **النسخة المصحّحة المستخدمة في التجربة:** `cleaned_improved_cicids2017.csv` — نسخة محسّنة من CICIDS2017 (2,099,971 تدفق × 83 عموداً) على نهج Engelen وآخرين 2021.
2. **بديل برمجي داخل Colab:** `!pip install idsdata` ثم `!idsdata download cic-ids2017 engelen2021`.
3. **المصدر الأصلي للداتاسيت:** موقع المعهد الكندي للأمن السيبراني (UNB-CIC) — https://www.unb.ca/cic/datasets/ids-2017.html

> بعد رفع الملف الأصلي إلى `data/raw/` شغّل الدفاتر بالترتيب لتُعاد توليد كل الملفات الوسيطة والنهائية تلقائياً.
