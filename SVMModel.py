# Import all libraries

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, classification_report

targetData = "log_SittingToLying_2026-11-29_22-01-45_data.csv"

globalSeed = 4643



# Functions

# Initialization Functions

def loadData():
    dataFrame = pd.read_csv(targetData)

    featuresDict = [                    # We want to use the features for acceleration magnitude and angular velocities
        'Amag',
        'AVx',
        'AVy',
        'AVz'
    ]

    label = 'Active'

    allFeaturesArr = dataFrame[featuresDict].values
    allLabelsArr = dataFrame[label].values

    return [allFeaturesArr, allLabelsArr]

def initSVM(trainSetScaled, seed):
    classifierSVM = SVC(kernel='linear', C=1.0, random_state=seed)

    classifierSVM.fit(trainSetScaled[0], trainSetScaled[1])

    return classifierSVM

# Data Processing Functions

def splitData(inputArr, labelArr, testSize = 0.2, seed = globalSeed):
    trainX, testX, trainY, testY = train_test_split(inputArr, labelArr, test_size=testSize, random_state=seed, stratify=labelArr)

    return [scaleUVariance(trainX), trainY], [scaleUVariance(testX), testY]

def scaleUVariance(dataArr):
    scaler = StandardScaler()
    scaledDataArr = scaler.fit_transform(dataArr)

    return scaledDataArr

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

    

def main():
    rawFeaturesArr, labelArr = loadData()

    trainSetScaled, testSetScaled = splitData(rawFeaturesArr, labelArr)

    SVMModel = initSVM(trainSetScaled, globalSeed)
    SVMPrediction = predictSVM(SVMModel, testSetScaled[0])

    accReport(SVMPrediction, testSetScaled[1])
    classReport(SVMPrediction, testSetScaled[1])

main()