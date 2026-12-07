from backend.inference import SVC_MODEL_PATH
from ml.training import load_split, make_svc, print_report, save_model


def main():
    x_train, y_train, x_test, y_test = load_split()
    model = make_svc().fit(x_train, y_train)
    print_report(y_test, model.predict(x_test), model.classes_)
    save_model(model, SVC_MODEL_PATH)


if __name__ == "__main__":
    main()
