import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import shap
import streamlit as st

from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay
)

st.set_page_config(page_title="Explainable AI (SHAP)", layout="wide")
st.title("Explainable AI (XAI) Using SHAP")
st.caption(
    "Random Forest on the Breast Cancer Wisconsin dataset, explained with SHAP. "
    "Educational demonstration only - not for medical diagnosis."
)


@st.cache_resource(show_spinner="Training model and computing SHAP values...")
def build():
    dataset = load_breast_cancer()
    X = pd.DataFrame(dataset.data, columns=dataset.feature_names)
    y = pd.Series(dataset.target, name="target")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )

    model = RandomForestClassifier(
        n_estimators=100,
        random_state=42,
        class_weight="balanced"
    )
    model.fit(X_train, y_train)

    explainer = shap.TreeExplainer(model)
    X_explain = X_test.iloc[:100]
    raw_shap = explainer(X_explain)

    if raw_shap.values.ndim == 3:
        shap_values = shap.Explanation(
            values=raw_shap.values[:, :, 1],
            base_values=raw_shap.base_values[:, 1],
            data=raw_shap.data,
            feature_names=X.columns.tolist()
        )
    else:
        shap_values = raw_shap
    return dataset, X, y, X_test, y_test, model, shap_values


dataset, X, y, X_test, y_test, model, shap_values = build()

c1, c2, c3 = st.columns(3)
c1.metric("Records", X.shape[0])
c2.metric("Features", X.shape[1])
c3.metric("Classes", ", ".join(dataset.target_names))

tab1, tab2, tab3, tab4 = st.tabs(
    ["Model evaluation", "Global SHAP", "Single prediction", "Top features"]
)

with tab1:
    y_pred = model.predict(X_test)
    st.metric("Accuracy", f"{round(accuracy_score(y_test, y_pred) * 100, 2)} %")
    st.text(classification_report(y_test, y_pred, target_names=dataset.target_names))
    cm = confusion_matrix(y_test, y_pred)
    fig, ax = plt.subplots()
    ConfusionMatrixDisplay(
        confusion_matrix=cm, display_labels=dataset.target_names
    ).plot(cmap="Blues", ax=ax)
    ax.set_title("Confusion Matrix")
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

with tab2:
    shap.plots.beeswarm(shap_values, max_display=12, show=False)
    plt.title("SHAP Summary Plot - Benign Class")
    plt.tight_layout()
    st.pyplot(plt.gcf())
    plt.close("all")

    shap.plots.bar(shap_values, max_display=12, show=False)
    plt.title("SHAP Feature Importance")
    plt.tight_layout()
    st.pyplot(plt.gcf())
    plt.close("all")

with tab3:
    idx = st.slider("Test sample to explain (index 0 = original project sample)",
                    0, len(shap_values) - 1, 0)
    sample = X_test.iloc[[idx]]
    prediction = model.predict(sample)[0]
    probabilities = model.predict_proba(sample)[0]

    st.write("Predicted class:", dataset.target_names[prediction])
    st.write("Malignant probability:", round(probabilities[0] * 100, 2), "%")
    st.write("Benign probability:", round(probabilities[1] * 100, 2), "%")

    shap.plots.waterfall(shap_values[idx], max_display=12, show=False)
    plt.title("SHAP Waterfall - Individual Prediction")
    plt.tight_layout()
    st.pyplot(plt.gcf())
    plt.close("all")

with tab4:
    mean_importance = np.abs(shap_values.values).mean(axis=0)
    importance_df = pd.DataFrame({
        "Feature": X.columns,
        "Mean Absolute SHAP": mean_importance
    }).sort_values("Mean Absolute SHAP", ascending=False)
    st.subheader("Top 10 features according to SHAP")
    st.dataframe(importance_df.head(10), hide_index=True, width="stretch")

st.info(
    "SHAP explains model behaviour but does not prove that a feature causes an outcome. "
    "Interpret results carefully, especially in high-stakes settings."
)
