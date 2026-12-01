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

# Data Processing Functions

def splitData(inputArr, labelArr, testSize = 0.2, seed = globalSeed):
    trainX, testX, trainY, testY = train_test_split(inputArr, labelArr, test_size=testSize, random_state=seed, stratify=labelArr)

    return [X_train, y_train], [X_test, y_test]



def main():
    rawFeaturesArr, labelArr = loadData()

    trainSet, testSet = splitData(rawFeaturesArr, labelArr)



main()