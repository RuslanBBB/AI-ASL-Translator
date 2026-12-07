import pandas as pd

from backend.inference import MODELS_DIR
from ml.training import load_split, make_random_forest, print_report, save_model


def main():
    x_train, y_train, x_test, y_test = load_split()
    model = make_random_forest().fit(x_train, y_train)

    print("Количество признаков:", x_train.shape[1])
    print(f"Train accuracy: {model.score(x_train, y_train):.4f}")
    print_report(y_test, model.predict(x_test), model.classes_)

    importance = pd.Series(model.feature_importances_, index=x_train.columns)
    print("\nВажные признаки:")
    print(importance.sort_values(ascending=False).head(15))

    save_model(model, MODELS_DIR / "random_forest.pkl")


if __name__ == "__main__":
    main()
