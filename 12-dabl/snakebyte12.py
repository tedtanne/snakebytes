# Snake_Byte[12]: Dabl, A High-Level Data Analysis Library in Python
import dabl
import dabl.pipelines
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.linear_model import LogisticRegression


# dabl 0.3.2 (its last release) passes multi_class= to LogisticRegression, which
# scikit-learn removed in 1.8. This shim drops the argument and hands back a plain
# LogisticRegression, so dabl runs on a current scikit-learn.
def _logistic_regression(*args, multi_class=None, **kwargs):
    return LogisticRegression(*args, **kwargs)


dabl.pipelines.LogisticRegression = _logistic_regression

# Load the Titanic dataset from the disk
titanic = pd.read_csv(dabl.datasets.data_path("titanic.csv"))

# check shape columns etc
print(titanic.shape)
# (1309, 14)
print(titanic.head())

# all that is good, tons of stuff going on here, but now let us ask dabl whats up:
titanic_clean = dabl.clean(titanic, verbose=1)

# a cool call to detect types
types = dabl.detect_types(titanic_clean)
print(types)

# lets do some eye candy
dabl.plot(titanic, 'survived')
plt.savefig("dabl_survived.png", dpi=100)
plt.show()

# let us try simple classification, if it works it works
fc = dabl.SimpleClassifier(random_state=0)
X = titanic_clean.drop("survived", axis=1)
y = titanic_clean.survived.astype(int)  # current dabl.clean leaves the labels as strings; scoring needs numbers
fc.fit(X, y)
