import pickle
import pandas as pd
import nltk
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

nltk.download("stopwords", quiet=True)

stemmer = PorterStemmer()
stop_words = set(stopwords.words("english"))


def clean_text(text):
    text = str(text).lower()
    text = "".join(ch for ch in text if ch.isalnum() or ch.isspace())
    words = [stemmer.stem(w) for w in text.split() if w not in stop_words]
    return " ".join(words)


def load_dataset():
    df = pd.read_csv("spam.csv", encoding="latin-1")[["v1", "v2"]]
    df.columns = ["label", "message"]
    df["label"] = df["label"].map({"ham": 0, "spam": 1})
    return df.dropna()


def main():
    print("[1/5] Dataset loading...")
    df = load_dataset()
    print(f"      Total: {len(df)} | Spam: {df.label.sum()} | Ham: {(df.label==0).sum()}")

    print("[2/5] Preprocessing...")
    df["cleaned"] = df["message"].apply(clean_text)

    print("[3/5] TF-IDF vectorization (word + bigram features)...")
    vectorizer = TfidfVectorizer(
        max_features=8000,
        ngram_range=(1, 2),
        min_df=2,
        sublinear_tf=True,
    )
    X = vectorizer.fit_transform(df["cleaned"])
    y = df["label"].values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    models = {
        "Logistic Regression": LogisticRegression(max_iter=1000, C=5.0, class_weight="balanced"),
        "Multinomial Naive Bayes": MultinomialNB(alpha=0.5),
        "Linear SVM": LinearSVC(C=0.5, class_weight="balanced"),
    }

    print("[4/5] Model comparison:")
    results = {}
    best_model, best_name, best_f1 = None, None, 0
    for name, model in models.items():
        model.fit(X_train, y_train)
        pred = model.predict(X_test)
        results[name] = {
            "accuracy": round(accuracy_score(y_test, pred), 4),
            "precision": round(precision_score(y_test, pred), 4),
            "recall": round(recall_score(y_test, pred), 4),
            "f1": round(f1_score(y_test, pred), 4),
        }
        print(f"      {name}: {results[name]}")
        if results[name]["f1"] > best_f1:
            best_model, best_name, best_f1 = model, name, results[name]["f1"]

    print("[5/5] Finding best decision threshold (kam false alarms ke liye)...")
    if hasattr(best_model, "predict_proba"):
        probs = best_model.predict_proba(X_test)[:, 1]
        best_threshold, best_score = 0.5, 0
        for t in [x / 100 for x in range(30, 81, 5)]:
            pred_t = (probs >= t).astype(int)
            score = f1_score(y_test, pred_t)
            if score > best_score:
                best_score, best_threshold = score, t
        print(f"      Best threshold: {best_threshold} (F1: {best_score:.4f})")
    else:
        best_threshold = 0.5

    print(f"      Saving best model: {best_name}")
    with open("spam_model.pkl", "wb") as f:
        pickle.dump({"model": best_model, "vectorizer": vectorizer,
                     "model_name": best_name,
                     "accuracy": results[best_name]["accuracy"],
                     "comparison": results,
                     "threshold": best_threshold}, f)
    print("Done! Ab app restart karein: py -m streamlit run app.py")


if __name__ == "__main__":
    main()