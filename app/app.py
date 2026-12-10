"""CyberShield AI - واجهة Streamlit لعرض النماذج واختبار حركة شبكة جديدة.

التشغيل محلياً:
    pip install -r requirements.txt
    streamlit run app.py
يتوقع مجلد models/ بجانب هذا الملف (من cybershield_app_bundle.zip الذي يولّده الدفتر 09).
"""
import json
import os
import time

import joblib
import numpy as np
import pandas as pd
import streamlit as st

D = os.environ.get('CS_MODELS_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models'))
NAMES = {'random_forest': 'Random Forest', 'xgboost': 'XGBoost', 'lightgbm': 'LightGBM',
         'lstm': 'LSTM', 'cnn1d': 'CNN-1D', 'ensemble': 'Ensemble (avg)'}
KIND = {'random_forest': 'تعلم آلة', 'xgboost': 'تعلم آلة', 'lightgbm': 'تعلم آلة',
        'lstm': 'تعلم عميق', 'cnn1d': 'تعلم عميق', 'ensemble': 'تجميع'}
AR_TYPE = {'Normal': 'طبيعي', 'DoS': 'DoS', 'DDoS': 'DDoS', 'PortScan': 'فحص منافذ PortScan',
           'Brute Force': 'تخمين كلمات المرور Brute Force', 'Web Attack': 'هجوم ويب', 'Bot': 'شبكة بوت Bot'}

st.set_page_config(page_title='CyberShield AI', page_icon='🛡️', layout='wide')
st.markdown('<style>.block-container{direction:rtl;text-align:right} table{direction:ltr}</style>',
            unsafe_allow_html=True)


@st.cache_resource
def load_all():
    prep = joblib.load(os.path.join(D, 'prep.joblib'))
    models = {}
    for n in ['random_forest', 'xgboost', 'lightgbm']:
        p = os.path.join(D, f'{n}.joblib')
        if os.path.exists(p):
            models[n] = joblib.load(p)
    try:
        import tensorflow as tf
        for n in ['lstm', 'cnn1d']:
            p = os.path.join(D, f'{n}.keras')
            if os.path.exists(p):
                models[n] = tf.keras.models.load_model(p)
    except ImportError:
        pass  # الواجهة تعمل بالنماذج الشجرية إن لم تُثبَّت TensorFlow
    metrics = json.load(open(os.path.join(D, 'metrics.json'), encoding='utf-8'))
    samples = pd.read_csv(os.path.join(D, 'sample_rows.csv'))
    info_p = os.path.join(D, 'app_info.json')
    info = json.load(open(info_p, encoding='utf-8')) if os.path.exists(info_p) else {}
    return prep, models, metrics, samples, info


prep, models, metrics, samples, info = load_all()
feats, scaler = prep['features'], prep['scaler']
classes, normal_id = prep['classes'], prep['normal_id']


def transform(df):
    """نفس المعالجة المستخدمة في التدريب: log1p(max(x,0)) ثم StandardScaler."""
    x = np.log1p(np.clip(df[feats].to_numpy(dtype='float64'), 0, None))
    return scaler.transform(x).astype('float32')


def predict(df, names):
    x = transform(df)
    out = {}
    for n in names:
        m = models[n]
        out[n] = (m.predict(x.reshape(len(x), -1, 1), verbose=0) if n in ('lstm', 'cnn1d')
                  else m.predict_proba(x))
    return out


def verdict(p, thr):
    """القرار: هجوم إذا 1 - P(طبيعي) >= العتبة، ونوعه = أعلى صنف هجومي."""
    p_att = 1 - p[normal_id]
    if p_att >= thr:
        q = p.copy(); q[normal_id] = -1
        k = int(np.argmax(q))
        return False, classes[k], float(p_att)
    return True, 'Normal', float(1 - p_att)


# ------------------------------- الشريط الجانبي -------------------------------
st.sidebar.title('🛡️ CyberShield AI')
page = st.sidebar.radio('الصفحة', ['النماذج ونتائجها', 'اختبار حركة جديدة', 'عن المشروع'])
st.sidebar.markdown('---')
st.sidebar.subheader('إعدادات المشرف')
default_model = info.get('selected', 'XGBoost')
thr = st.sidebar.slider('عتبة اعتبار السجل هجوماً', 0.05, 0.95, 0.50, 0.05,
                        help='الحركة تُعد هجوماً إذا كان احتمال الهجوم (1 − احتمال الطبيعي) ≥ العتبة')
st.sidebar.caption(f'النموذج المختار في التجربة: **{default_model}**')
st.sidebar.caption(f'النماذج المحمّلة: {", ".join(NAMES[n] for n in models)}')

# ------------------------------- صفحة النماذج -------------------------------
if page == 'النماذج ونتائجها':
    st.title('النماذج المدرَّبة ونتائجها على مجموعة الاختبار')
    rows = []
    for k, v in metrics.items():
        rows.append({'النموذج': NAMES.get(k, k), 'النوع': KIND.get(k, ''), 'Macro-F1': v['macro_f1'],
                     'Accuracy': v['accuracy'], 'F1 (ثنائي)': v['bin_f1'], 'Recall (ثنائي)': v['bin_recall'],
                     'FPR %': v['bin_fpr'] * 100, 'ROC-AUC': v.get('bin_auc', np.nan),
                     'FPR % (توزيع طبيعي)': v.get('natural', {}).get('bin_fpr', np.nan) * 100,
                     'الفجوة': v['gap'], 'زمن سجل (ms)': v['latency_ms_single_row']})
    tbl = pd.DataFrame(rows).set_index('النموذج')
    st.dataframe(tbl.style.format('{:.4f}', subset=tbl.columns.drop('النوع'))
                 .highlight_max(subset=['Macro-F1', 'F1 (ثنائي)'], color='#c8f7c5')
                 .highlight_min(subset=['FPR %'], color='#c8f7c5'), width='stretch')
    c1, c2 = st.columns(2)
    for col, img in [(c1, '00_models_comparison.png'), (c2, '00b_per_class_recall.png')]:
        p = os.path.join(D, img)
        if os.path.exists(p):
            col.image(p, width='stretch')

    st.markdown('---')
    name = st.selectbox('تفاصيل نموذج', list(metrics), format_func=lambda k: NAMES.get(k, k))
    m = metrics[name]
    pc = pd.DataFrame({c: m['per_class'][c] for c in classes}).T[['precision', 'recall', 'f1-score', 'support']]
    pc.index = [f'{c} ({AR_TYPE.get(c, c)})' for c in pc.index]
    c1, c2 = st.columns([2, 3])
    c1.subheader('الأداء لكل نوع حركة')
    c1.dataframe(pc.style.format({'precision': '{:.4f}', 'recall': '{:.4f}', 'f1-score': '{:.4f}', 'support': '{:,.0f}'}))
    c2.subheader('مصفوفة الالتباس (الصفوف: الحقيقي، الأعمدة: المتوقع)')
    c2.dataframe(pd.DataFrame(m['cm'], index=classes, columns=classes))
    p = os.path.join(D, f'07_{name}_evaluation.png')
    if os.path.exists(p):
        st.image(p, width='stretch')
    if info.get('features_importance'):
        st.subheader('أهم الميزات (Random Forest)')
        st.bar_chart(pd.Series(info['features_importance']).sort_values(ascending=False))

# ------------------------------- صفحة الاختبار -------------------------------
elif page == 'اختبار حركة جديدة':
    st.title('اختبار حركة شبكة جديدة')
    mode = st.radio('طريقة الإدخال', ['عينة جاهزة من الاختبار', 'إدخال يدوي', 'رفع ملف CSV'], horizontal=True)
    chosen = st.multiselect('النماذج', list(models), default=list(models), format_func=lambda k: NAMES[k])
    if not chosen:
        st.warning('اختر نموذجاً واحداً على الأقل'); st.stop()

    if mode == 'رفع ملف CSV':
        up = st.file_uploader('ملف CSV يحوي أعمدة الميزات', type='csv')
        st.caption('الأعمدة المطلوبة: ' + ', '.join(feats))
        if up is not None:
            df = pd.read_csv(up); df.columns = df.columns.str.strip()
            missing = [f for f in feats if f not in df.columns]
            if missing:
                st.error(f'أعمدة ناقصة: {missing}'); st.stop()
            df = df.replace([np.inf, -np.inf], np.nan).fillna(pd.Series(prep['medians']))
            t0 = time.time(); P = predict(df, chosen); dt = (time.time() - t0) * 1000
            avg = np.mean(list(P.values()), axis=0)
            out = df.copy()
            for n, p in P.items():
                out[f'{NAMES[n]}'] = [verdict(r, thr)[1] for r in p]
            out['القرار النهائي'] = [verdict(r, thr)[1] for r in avg]
            out['الثقة'] = [round(verdict(r, thr)[2], 4) for r in avg]
            st.success(f'حُلل {len(df):,} سجلاً في {dt:.0f} ms')
            st.dataframe(out, width='stretch')
            st.bar_chart(out['القرار النهائي'].value_counts())
            st.download_button('تنزيل النتائج CSV', out.to_csv(index=False).encode('utf-8-sig'), 'cybershield_results.csv')
        st.stop()

    if mode == 'عينة جاهزة من الاختبار':
        t = st.selectbox('نوع الحركة', ['الكل'] + classes, format_func=lambda c: AR_TYPE.get(c, c))
        pool = samples if t == 'الكل' else samples[samples['type'] == t]
        i = st.number_input('رقم العينة', 0, max(len(pool) - 1, 0), 0)
        r = pool.iloc[int(i)]
        row = {f: float(r[f]) for f in feats}
        st.info(f'النوع الحقيقي لهذه العينة: **{r["type"]}**')
        st.dataframe(pd.DataFrame([row]), width='stretch')
    else:
        st.caption('القيم الافتراضية هي وسيط كل ميزة في بيانات التدريب؛ غيّر ما تريد فقط.')
        cols = st.columns(3)
        row = {f: cols[j % 3].number_input(f, value=float(prep['medians'][f]), min_value=0.0, format='%.4f')
               for j, f in enumerate(feats)}

    if st.button('🔍 تحليل', type='primary'):
        X = pd.DataFrame([row])
        t0 = time.time(); P = predict(X, chosen); dt = (time.time() - t0) * 1000
        res = []
        for n, p in P.items():
            is_norm, lab, conf = verdict(p[0], thr)
            res.append({'النموذج': NAMES[n], 'النتيجة': '✅ طبيعي' if is_norm else f'⛔ هجوم: {lab}', 'الثقة': f'{conf:.1%}'})
        st.table(pd.DataFrame(res).set_index('النموذج'))
        avg = np.mean([p[0] for p in P.values()], axis=0)
        is_norm, lab, conf = verdict(avg, thr)
        msg = f'القرار النهائي (متوسط احتمالات {len(P)} نماذج): ' + ('✅ حركة طبيعية' if is_norm else f'⛔ هجوم من نوع {lab}') + f' — ثقة {conf:.1%}'
        (st.success if is_norm else st.error)(msg)
        st.caption(f'زمن التنبؤ: {dt:.0f} ms')
        st.subheader('احتمال كل نوع حركة')
        st.bar_chart(pd.Series(avg, index=classes))

# ------------------------------- عن المشروع -------------------------------
else:
    st.title('عن CyberShield AI')
    st.markdown("""
نظام يصنّف تدفقات الشبكة (CICIDS2017) إلى **طبيعي** أو **نوع الهجوم** باستخدام خمس خوارزميات:
Random Forest وXGBoost وLightGBM (تعلم آلة) وLSTM وCNN-1D (تعلم عميق).

- كل نموذج متعدد الأصناف، ويُشتق منه القرار الثنائي: احتمال الهجوم = 1 − احتمال الطبيعي.
- القرار النهائي = متوسط احتمالات النماذج المختارة.
- البيانات: عينة > 500 ألف سجل فريد بعد حذف المكرر، مقسمة طبقياً 70/15/15.
- **تنبيه:** الإدخال اليدوي قد ينتج تركيبات غير واقعية؛ للعرض استخدم «عينة جاهزة».
""")
    st.write('الميزات المستخدمة:', feats)
    st.write('أنواع الحركة:', classes)
