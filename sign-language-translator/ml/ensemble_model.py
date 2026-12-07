from sklearn.ensemble import HistGradientBoostingClassifier, VotingClassifier
from sklearn.metrics import accuracy_score, f1_score

from backend.inference import ENSEMBLE_MODEL_PATH
from ml.training import (
    RANDOM_STATE,
    load_split,
    make_knn,
    make_random_forest,
    make_svc,
    print_report,
    save_model,
)


def main():
    x_train, y_train, x_test, y_test = load_split()
    members = [("KNN", make_knn()), ("SVC", make_svc()), ("Random Forest", make_random_forest())]
    ensemble = VotingClassifier(
        estimators=members,
        voting="hard",
        # Two agreeing models win. With three different labels, keep SVC's vote.
        weights=[2, 3, 2],
    ).fit(x_train, y_train)

    boosting = HistGradientBoostingClassifier(random_state=RANDOM_STATE).fit(x_train, y_train)
    ensemble_predictions = ensemble.predict(x_test)
    # VotingClassifier trains its members on encoded labels.
    predictions = {
        name: ensemble.le_.inverse_transform(model.predict(x_test))
        for (name, _), model in zip(members, ensemble.estimators_)
    }
    predictions["Градиентный бустинг"] = boosting.predict(x_test)
    predictions["Голосование"] = ensemble_predictions

    print("Обучение: session_01. Оценка: session_02.")
    print(f"{'Модель':<22} {'Accuracy':>8} {'Macro F1':>8}")
    for name, predicted in predictions.items():
        accuracy = accuracy_score(y_test, predicted)
        macro_f1 = f1_score(y_test, predicted, average="macro", zero_division=0)
        print(f"{name:<22} {accuracy:>8.4f} {macro_f1:>8.4f}")

    print("\nОтчёт по ансамблю")
    print_report(y_test, ensemble_predictions, ensemble.classes_)
    save_model(ensemble, ENSEMBLE_MODEL_PATH)


if __name__ == "__main__":
    main()
