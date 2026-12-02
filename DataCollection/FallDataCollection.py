from sense_hat import SenseHat
from datetime import datetime
import os
import time, csv, math

rpiSense = SenseHat()
rpiSense.clear()

FOLDER_PATH = "DataCollection/"

LED_SCREEN_SIZE = 8

GREETING_TEXT = "FALL DETECTION SYSTEM - SAM WANG - IBEHS 4QZ3"

DEFAULT_SCROLL_SPEED = 0.03
DEFAULT_TEXT_COLOR = (255, 255, 255)
COLOR_ARRAY = [
    (255, 0, 0),
    (255, 182, 0),
    (109, 255, 0),
    (0, 255, 73),
    (0, 255, 255),
    (0, 73, 255),
    (109, 0, 255),
    (255, 0, 255)
]

BORDER_COLOR_DICT = {
    "IDLE" : (255, 255, 255),
    "CORE" : (0, 255, 0),
    "TARGET" : (255, 0, 255),
}



# Initialization Functions
def initializeSensors():
    rpiSense.set_imu_config(False, True, True)
    print("delete later")

def initializeSystem():
    screenFlairLED()
    initializeSensors()

    screenClear()
    setScreenText(GREETING_TEXT)



# Startup Screen Flair Functions
def screenFlairCoordinateControl(coordIndex, rowIndex):
    coordinateArray = []

    for i in range(coordIndex + 1):
        targetPos = [int(rowIndex - i - ((rowIndex - coordIndex) / 2)), int(i + ((rowIndex - coordIndex) / 2))]
        coordinateArray.append(targetPos)

    return coordinateArray

def screenFlairLEDControl(targRowIndex, coordArray):
    targetColor = COLOR_ARRAY[targRowIndex]

    for coord in coordArray:
        rpiSense.set_pixel(coord[0], coord[1], targetColor)
        time.sleep(0.05)

def screenFlairLED():
    rowIndex = 0
    
    for rowIndexRaw in range(LED_SCREEN_SIZE * -1 + 1, LED_SCREEN_SIZE):
        coordIndex = -1 * abs(rowIndexRaw) + (LED_SCREEN_SIZE - 1)  # the first input of the coordinate control function takes an absolute value function y = -|x| + 7, which will output 7 descending to 0, then ascending to 7
        rowIndex = rowIndexRaw + LED_SCREEN_SIZE - 1                # second input will simply shift the raw index so output begins at 0, then increments up to 13

        targetCoordinateArray = screenFlairCoordinateControl(coordIndex, rowIndex)
        screenFlairLEDControl(coordIndex, targetCoordinateArray)



# LED Screen Functions:
def setScreenText(screenText, textColor = DEFAULT_TEXT_COLOR, scrollSpeed = DEFAULT_SCROLL_SPEED):
    rpiSense.show_message(screenText, text_colour = textColor, scroll_speed = scrollSpeed)
    print(screenText)

def screenClear():
    rpiSense.clear(255, 255, 255)
    print("Cleared Screen")

def setScreenBorder(borderColor):
    for i in range(LED_SCREEN_SIZE):
        rpiSense.set_pixel(i, 0, borderColor)
        rpiSense.set_pixel(i, 7, borderColor)
        rpiSense.set_pixel(0, i, borderColor)
        rpiSense.set_pixel(7, i, borderColor)

    print("Border set to: " + str(borderColor))

def flashScreenBorder(borderType):
    borderColor = BORDER_COLOR_DICT[borderType]

    setScreenBorder(borderColor)
    time.sleep(0.2)
    screenClear()
    time.sleep(0.2)


# Accelerometer/Gyroscope Functions
def getAccelerometerData():
    accelerationRaw = rpiSense.get_accelerometer_raw()

    # test data! delete later :)
    # accelerationRaw = {'x': (random.randint(0, 100)) / 100,'y': (random.randint(0, 100)) / 100,'z': (random.randint(0, 100)) / 100}

    Ax = accelerationRaw['x']
    Ay = accelerationRaw['y']
    Az = accelerationRaw['z']

    AMag = math.sqrt(Ax**2 + Ay**2 + Az**2)

    return [Ax, Ay, Az, AMag]

def getGyroOrientationData():
    oriRaw = rpiSense.get_orientation()
    
    # test data! delete later :)
    # oriRaw = {'pitch': (random.randint(0, 100)) / 100,'roll': (random.randint(0, 100)) / 100,'yaw': (random.randint(0, 100)) / 100}
    
    return [oriRaw['pitch'], oriRaw['roll'], oriRaw['yaw']]

def getGyroAngVelData():
    angVelRaw = rpiSense.get_gyroscope_raw()
        
    # test data! delete later :)
    # angVelRaw = {'x': (random.randint(0, 100)) / 100,'y': (random.randint(0, 100)) / 100,'z': (random.randint(0, 100)) / 100}
        
    return [angVelRaw['x'], angVelRaw['y'], angVelRaw['z']]



# Joystick Functions
def getJSEvents():
    actionsArray = []

    for event in rpiSense.stick.get_events():
        eventDir = event.direction
        eventType = event.action

        actionsArray.append([eventDir, eventType])

    return actionsArray

def getMeasure():
    while True:
        for event in getJSEvents():
            result = updateMeasureFlag(event)
            if result is not None:
                return result

        time.sleep(0.05)



# State Initialization Functions

def initIdleState():
    borderColor = BORDER_COLOR_DICT['IDLE']

    setScreenText("IDLE", textColor=borderColor)
    setScreenBorder(borderColor)

def initCoreState():
    borderColor = BORDER_COLOR_DICT['CORE']

    setScreenText("CORE", textColor=borderColor)
    setScreenBorder(borderColor)

    startPos = None
    endPos = None

    time.sleep(2)

    setScreenText("START", textColor=borderColor, scrollSpeed=0.05)
    startPos = getMeasure()

    if startPos == 'EXIT':
        return 'IDLE', None, None

    setScreenText("END", textColor=borderColor, scrollSpeed=0.05)
    endPos = getMeasure()

    if endPos == 'EXIT':
        return 'IDLE', None, None

    return 'CORE', startPos, endPos

def initTargetState():
    borderColor = BORDER_COLOR_DICT['TARGET']

    setScreenText("TARGET", textColor=borderColor)
    setScreenBorder(borderColor)



# Update Flag Functions

def updateStateFlag(event):
    direction = event[0]
    type = event[1]

    if type == 'pressed':
        if direction == 'down':
            return 'CORE'
        elif direction == 'up':
            return 'TARGET'
    return None

def updateMeasureFlag(event):
    direction = event[0]
    type = event[1]

    if type == 'pressed':
        if direction == 'down':
            return 'EXIT'
        elif direction == 'up':
            return 'SIT'
        elif direction == 'left':
            return 'LIE'
        elif direction == 'right':
            return 'STAND'
        elif direction == 'middle':
            return 'ENTER'
    return None

def updateActiveFlag(event):
    direction = event[0]
    type = event[1]

    if type == 'pressed':
        if direction == 'middle':
            return 'ENTER'
        if direction == 'up':
            return 'TOGGLE'
    return None



# CSV Functions:
def initCSV(startPos, endPos):
    os.makedirs("DataCollection", exist_ok=True)
    fileName = FOLDER_PATH + "log_" + startPos + "to" + endPos + "_" + datetime.now().strftime ("%Y-%m-%d_%H-%M-%S") + "_data.csv"

    dataFile = open(fileName, "w", newline = '')
    writer = csv.writer(dataFile)

    writer.writerow(["Start Pos", "End Pos", "Time", "Active", "Ax", "Ay", "Az", "Amag", "Pitch", "Roll", "Yaw", "AVx", "AVy", "AVz"])

    return [fileName, dataFile, writer]

def closeCSV(csvArray):
    csvArray[1].close()

def writeRowCSV(csvArray, startPos, endPos, activeState, accelUnit, oriUnit, AVUnit):
    csvArray[2].writerow([
        startPos,
        endPos,
        datetime.now().isoformat(), 
        activeState, 
        accelUnit[0], accelUnit[1], accelUnit[2], accelUnit[3],
        oriUnit[0], oriUnit[1], oriUnit[2],
        AVUnit[0], AVUnit[1], AVUnit[2]
    ])

    csvArray[1].flush()


# Measure Functions:
def measureCore(startPos, endPos, csvArray):
    activeState = 0

    while True:
        for event in getJSEvents():
            result = updateActiveFlag(event)

            if result == "ENTER":
                return
            elif result == "TOGGLE":
                activeState = 1 - activeState
        writeRowCSV(csvArray, startPos, endPos, activeState, getAccelerometerData(), getGyroOrientationData(), getGyroAngVelData())

        time.sleep(0.05)

# Main Function:

def main():
    screenClear()
    initializeSystem()

    time.sleep(1)

    stateFlag = 'IDLE'
    initIdleState()
    rpiSense.stick.get_events() # Due to how this function works, calling this func. without storing any data will simply clear all inputs made b4 initialization is finished

    try:
        while True:
            for event in getJSEvents():
                newState = updateStateFlag(event)
                if newState is None or newState == stateFlag:
                    continue

                stateFlag = newState

                if stateFlag == 'CORE':
                    stateFlag, startPos, endPos = initCoreState()

                    if stateFlag == 'CORE':
                        csvArray = initCSV(startPos, endPos)

                        try:
                            measureCore(startPos, endPos, csvArray)
                            flashScreenBorder('CORE')
                            time.sleep(0.05)
                        finally:
                            closeCSV(csvArray)

                        stateFlag = 'IDLE'

                elif stateFlag == 'TARGET':
                    initTargetState()

                    TARGET_START = "STAND"
                    TARGET_END = "LIE"

                    csvArray = initCSV(TARGET_START, TARGET_END)

                    try:
                        measureCore(TARGET_START, TARGET_END, csvArray)
                        flashScreenBorder('TARGET')
                    finally:
                        closeCSV(csvArray)
                    
                    stateFlag = 'IDLE'

                if stateFlag == 'IDLE':
                    initIdleState()

                break
            time.sleep(0.05)

    finally:
        rpiSense.clear()



main()