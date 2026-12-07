# Import all libraries

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, ConfusionMatrixDisplay

FOLDER_PATH = "DataCollection/"
targetFile = "log_FallDet_COMBINED.csv"

globalSeed = 3463



# Functions

# Initialization Functions

def loadData():
    dataFrame = pd.read_csv(FOLDER_PATH + targetFile)

    featuresDict = [                    # We want to use the features for acceleration magnitude and angular velocities
        'AMag',
        'AVx',
        'AVy',
        'AVz'
    ]

    label = 'Active'

    allFeaturesArr = dataFrame[featuresDict].values
    allLabelsArr = dataFrame[label].values

    return [allFeaturesArr, allLabelsArr]

def initSVM(trainXScaled, trainY, seed):
    classifierSVM = SVC(kernel='linear', C=1.0, random_state=seed)

    classifierSVM.fit(trainXScaled, trainY)

    return classifierSVM

# Data Processing Functions

def splitData(inputArr, labelArr, testSize = 0.2, seed = globalSeed):
    trainX, testX, trainY, testY = train_test_split(inputArr, labelArr, test_size=testSize, random_state=seed, stratify=labelArr)

    scaler, scaledTrainX, scaledTestX = scaleUVariance(trainX, testX)

    return scaler, [trainX, trainY], [scaledTrainX, trainY], [scaledTestX, testY]

def scaleUVariance(trainX, testX):
    scaler = StandardScaler()
    scaledTrainX = scaler.fit_transform(trainX)
    scaledTestX = scaler.transform(testX)

    return scaler, scaledTrainX, scaledTestX

def predictSVM(model, testXScaled):
    return model.predict(testXScaled)

# Results Printing Functions

def accReport(prediction, outputTest):
    accuracy = accuracy_score(prediction, outputTest)

    print("\n\n===== ACCURACY REPORT =====\n")
    print("Accuracy Score: ", round(accuracy, 2))

def classReport(prediction, outputTest):
    classNames = ['Inactive', 'Active']
    classMatrix = classification_report(outputTest, prediction, target_names=classNames)

    print("\n\n===== CLASSIFICATION MATRIX =====\n")
    print(classMatrix)

def confusionMatrix(prediction, outputTest):
    ConfusionMatrixDisplay.from_predictions(outputTest, prediction, labels=[1, 0], display_labels=["Inactive (1)", "Active (0)"])

    plt.xlabel("Predicted")
    plt.ylabel("Actual")
    plt.title('SVM Confusion Matrix')

    plt.show()


def plotDecisionBound(X, y, model, scaler, i1, i2):
    indexDict = {
        0 : "Amag",
        1 : "AVx",
        2 : "AVy",
        3 : "AVz"
    }

    meshStep = 0.02

    xMin, xMax = X[:, i1].min() - 1, X[:, i1].max() + 1
    yMin, yMax = X[:, i2].min() - 1, X[:, i2].max() + 1

    xx, yy = np.meshgrid(np.arange(xMin, xMax, meshStep), np.arange(yMin, yMax, meshStep))

    grid = np.tile(X.mean(axis=0), (xx.size, 1))
    grid[:, i1] = xx.ravel()
    grid[:, i2] = yy.ravel()

    Z = model.predict(scaler.transform(grid)).reshape(xx.shape)

    plt.contourf(xx, yy, Z, cmap=plt.cm.coolwarm, alpha=0.3)
    plt.scatter(X[:, i1], X[:, i2], c=y, cmap=plt.cm.coolwarm, edgecolors='k')

    plt.xlabel(indexDict[i1])
    plt.ylabel(indexDict[i2])
    plt.title('SVM Decision Boundary - ' + indexDict[i1] + ' vs. ' + indexDict[i2])

    plt.show()



# Main Function

def main():
    rawFeaturesArr, labelArr = loadData()

    svmScaler, trainSetRaw, trainSetScaled, testSetScaled = splitData(rawFeaturesArr, labelArr)

    SVMModel = initSVM(trainSetScaled[0], trainSetScaled[1], globalSeed)
    SVMPrediction = predictSVM(SVMModel, testSetScaled[0])

    accReport(SVMPrediction, testSetScaled[1])
    classReport(SVMPrediction, testSetScaled[1])
    confusionMatrix(SVMPrediction, testSetScaled[1])

    plotDecisionBound(trainSetRaw[0], trainSetRaw[1], SVMModel, svmScaler, 0, 1)
    plotDecisionBound(trainSetRaw[0], trainSetRaw[1], SVMModel, svmScaler, 0, 2)
    plotDecisionBound(trainSetRaw[0], trainSetRaw[1], SVMModel, svmScaler, 0, 3)

main()