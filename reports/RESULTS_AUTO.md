# نتائج تجربة CyberShield AI (مولّد تلقائياً من الدفتر 09)

تاريخ التوليد: 2026-12-10 13:27. كل الأرقام أدناه ناتجة من تشغيل الدفاتر 01–07 على Colab، أما الدفتر 08 فاقتصر على فحص اختيار الميزات وتوثيق عدم الحاجة إلى إعادة التدريب بسبب تطابق مجموعتي الميزات.

## 1. البيانات

- الملف الأصلي: 2,099,971 صفاً × 83 عموداً؛ المكرر تماماً 384,645 (18.32%).
- بعد التنظيف: 1,714,949 سجلاً فريداً و82 ميزة؛ حُذف 384,645 مكرراً و226 سجلاً متعارض الوسم، والأعمدة المحذوفة: لا شيء.
- المستبعد: Infiltration وHeartbleed، والعائلات تحت 500 سجل: {'Web Attack': 104}.
- العينة النهائية: **520,000 سجلاً فريداً** (الهجمات 50.08%)، مقسمة إلى تدريب 364,000 وتحقق 78,000 واختبار 78,000؛ واختبار بالتوزيع الطبيعي 237,507 (الطبيعي 83.55%).

|  | available | sampled | share_in_sample_% |
| --- | --- | --- | --- |
| Bot | 736 | 736 | 0.14 |
| Brute Force | 6933 | 6933 | 1.33 |
| DDoS | 95144 | 95144 | 18.3 |
| DoS | 171634 | 150000 | 28.85 |
| Normal | 1432904 | 259589 | 49.92 |
| PortScan | 7598 | 7598 | 1.46 |

## 2. الميزات المختارة

اختيرت 20 ميزة بأهمية Random Forest مع منع التكرار (ارتباط < 0.95). Protocol ضمنها: لا.

1. `Bwd Segment Size Avg` (أهمية 0.0572)
2. `Bwd Packet Length Max` (أهمية 0.0479)
3. `PSH Flag Count` (أهمية 0.0446)
4. `Fwd Packet Length Mean` (أهمية 0.0370)
5. `Total Length of Bwd Packet` (أهمية 0.0333)
6. `Fwd Packet Length Max` (أهمية 0.0327)
7. `Bwd Header Length` (أهمية 0.0312)
8. `Packet Length Variance` (أهمية 0.0294)
9. `Total Length of Fwd Packet` (أهمية 0.0276)
10. `Bwd Init Win Bytes` (أهمية 0.0261)
11. `Fwd PSH Flags` (أهمية 0.0209)
12. `Down/Up Ratio` (أهمية 0.0206)
13. `FWD Init Win Bytes` (أهمية 0.0192)
14. `Fwd Packet Length Std` (أهمية 0.0190)
15. `Fwd Header Length` (أهمية 0.0142)
16. `Total TCP Flow Time` (أهمية 0.0127)
17. `Fwd IAT Std` (أهمية 0.0110)
18. `Fwd Seg Size Min` (أهمية 0.0106)
19. `Flow Bytes/s` (أهمية 0.0105)
20. `Bwd IAT Min` (أهمية 0.0101)

## 3. التدريب (الجولة/الدورة المعتمدة وزمن التدريب)

|  | الجولة/الدورة المعتمدة | زمن التدريب (ث) | Macro-F1 تدريب | Macro-F1 تحقق | الفجوة |
| --- | --- | --- | --- | --- | --- |
| Random Forest | 200 trees (fixed ensemble) | 113.1 | 1.0000 | 0.9993 | 0.0007 |
| XGBoost | best round 213 / 300 (early stopping 20) | 75.6 | 0.9998 | 0.9992 | 0.0005 |
| LightGBM | best round 65 / 300 (early stopping 20) | 36.6 | 0.9999 | 0.9991 | 0.0009 |
| LSTM | stopped at epoch 15/20, best epoch 12 (val_loss 0.0327) | 111.4 | 0.9443 | 0.9510 | -0.0066 |
| CNN-1D | stopped at epoch 15/20, best epoch 12 (val_loss 0.0045) | 64.8 | 0.9944 | 0.9940 | 0.0005 |

## 4. النتائج على مجموعة الاختبار

|  | macro_f1 | accuracy | bin_f1 | bin_recall | bin_fpr | bin_auc | gap | latency_ms_single_row |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Random Forest | 0.9983 | 0.9998 | 0.9998 | 0.9998 | 0.02% | 1.0000 | 0.0017 | 45.73 ms |
| XGBoost | 0.9993 | 0.9999 | 0.9999 | 1.0000 | 0.02% | 1.0000 | 0.0005 | 0.71 ms |
| LightGBM | 0.9984 | 0.9998 | 0.9998 | 0.9999 | 0.03% | 1.0000 | 0.0015 | 4.00 ms |
| LSTM | 0.9454 | 0.9882 | 0.9882 | 0.9980 | 2.18% | 0.9996 | -0.0010 | 125.88 ms |
| CNN-1D | 0.9901 | 0.9987 | 0.9988 | 0.9995 | 0.20% | 1.0000 | 0.0043 | 81.22 ms |
| Ensemble (avg) | 0.9991 | 0.9998 | 0.9998 | 0.9999 | 0.03% | 1.0000 | 0.0009 | 221.94 ms |

### Recall لكل نوع حركة

|  | Bot | Brute Force | DDoS | DoS | Normal | PortScan |
| --- | --- | --- | --- | --- | --- | --- |
| Random Forest | 0.9909 | 0.9990 | 1.0000 | 1.0000 | 0.9998 | 0.9965 |
| XGBoost | 1.0000 | 0.9990 | 1.0000 | 1.0000 | 0.9998 | 1.0000 |
| LightGBM | 0.9909 | 0.9990 | 1.0000 | 1.0000 | 0.9997 | 0.9991 |
| LSTM | 1.0000 | 0.9981 | 0.9998 | 0.9970 | 0.9785 | 0.9895 |
| CNN-1D | 1.0000 | 0.9990 | 0.9998 | 0.9998 | 0.9980 | 0.9904 |
| Ensemble (avg) | 1.0000 | 0.9990 | 1.0000 | 1.0000 | 0.9997 | 0.9982 |

### F1 لكل نوع حركة

|  | Bot | Brute Force | DDoS | DoS | Normal | PortScan |
| --- | --- | --- | --- | --- | --- | --- |
| Random Forest | 0.9954 | 0.9995 | 1.0000 | 1.0000 | 0.9998 | 0.9952 |
| XGBoost | 1.0000 | 0.9995 | 1.0000 | 1.0000 | 0.9999 | 0.9965 |
| LightGBM | 0.9954 | 0.9995 | 1.0000 | 1.0000 | 0.9998 | 0.9956 |
| LSTM | 0.9524 | 0.9844 | 0.9999 | 0.9971 | 0.9881 | 0.7505 |
| CNN-1D | 0.9692 | 0.9986 | 0.9999 | 0.9994 | 0.9987 | 0.9750 |
| Ensemble (avg) | 1.0000 | 0.9995 | 1.0000 | 1.0000 | 0.9998 | 0.9952 |

أضعف نوع (أقل Recall عبر النماذج): **Normal** بقيمة 0.9785.

## 5. التوزيع الطبيعي وTCP فقط

|  | FPR (توزيع طبيعي) | Precision الهجوم (توزيع طبيعي) | Macro-F1 (TCP فقط) | Macro-F1 (الكل) |
| --- | --- | --- | --- | --- |
| Random Forest | 0.01% | 0.9995 | 0.9986 | 0.9983 |
| XGBoost | 0.02% | 0.9992 | 0.9996 | 0.9993 |
| LightGBM | 0.02% | 0.9992 | 0.9987 | 0.9984 |
| LSTM | 2.05% | 0.9054 | 0.9467 | 0.9454 |
| CNN-1D | 0.17% | 0.9917 | 0.9906 | 0.9901 |
| Ensemble (avg) | 0.02% | 0.9990 | 0.9994 | 0.9991 |

## 7. اختيار النموذج

المعيار: أعلى Macro-F1 بشرط FPR < 2.00% وفجوة < 0.02. المستوفون: Random Forest, XGBoost, LightGBM, CNN-1D.
**النموذج المختار: XGBoost** (Macro-F1 = 0.9993، FPR = 0.02%)، والفرق عن LightGBM 0.0009 نقطة.

التجميع (متوسط الخمسة): Macro-F1 = 0.9991، FPR = 0.03%.

## 8. المخططات

- `plots/00_models_comparison.png`
- `plots/00b_per_class_recall.png`
- `plots/00c_time_comparison.png`
- `plots/01a_class_distribution_original.png`
- `plots/01b_correlation_heatmap.png`
- `plots/02_cleaning_steps_and_families.png`
- `plots/03_sample_and_split.png`
- `plots/04a_feature_importance_selection.png`
- `plots/04b_top_features_by_type.png`
- `plots/05_lightgbm_learning_curve.png`
- `plots/05_xgboost_learning_curve.png`
- `plots/05a_random_forest_trees_curve.png`
- `plots/06_cnn1d_epochs_curve.png`
- `plots/06_lstm_epochs_curve.png`
- `plots/07_cnn1d_evaluation.png`
- `plots/07_confusion_counts_all.png`
- `plots/07_ensemble_evaluation.png`
- `plots/07_lightgbm_evaluation.png`
- `plots/07_lstm_evaluation.png`
- `plots/07_random_forest_evaluation.png`
- `plots/07_roc_pr_all_models.png`
- `plots/07_xgboost_evaluation.png`