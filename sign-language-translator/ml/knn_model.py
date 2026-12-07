from ml.training import load_split, make_knn, print_report


def main():
    x_train, y_train, x_test, y_test = load_split()
    model = make_knn().fit(x_train, y_train)
    print_report(y_test, model.predict(x_test), model.classes_)


if __name__ == "__main__":
    main()
