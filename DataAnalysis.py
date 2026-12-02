import pandas as pd
import matplotlib.pyplot as plt

FOLDER_PATH = "DataCollection/"

dataFrame = pd.read_csv(FOLDER_PATH + "log_SittingToLying_2026-11-29_22-01-45_data.csv") # Format: log_ACTIVITYTYPE_YYYY-MM-DD_HH-MM-SS_data.csv

# Acceleration Vs. Time Graph

plt.figure (figsize = (10 ,4))

plt.plot(dataFrame["Amag"], label=" Acceleration - magnitude ")
plt. plot(dataFrame["Active"]*2 , label="Activity - (x2)")

plt.title("Acceleration Vs. Time")
plt.xlabel("Time")
plt.ylabel("Acceleration")

plt.legend ()
plt.tight_layout ()

plt.show ()

# Angular Velocity Vs. Time Graphs

plt.figure (figsize = (10 ,4))

plt.plot(dataFrame["AVx"], label=" AVx ")
plt.plot(dataFrame["AVy"], label=" AVy ")
plt.plot(dataFrame["AVz"], label=" AVz ")
plt. plot(dataFrame["Active"]*2 , label="Activity - (x2)")

plt.title("Angular Velocity Vs. Time")
plt.xlabel("Time")
plt.ylabel("Angular Velocity")

plt.legend ()
plt.tight_layout ()

plt.show ()