from classes import *
from Preprocessing import *
from main import Ref, OptimalExp, calculateSegmentsOccupancyExp, networkOccupancy, exportResultsToExcelExp


#'''
for network_model in range(1, 5):
    for allowed_misses in range(1, 2):
        # reference 
        # ButtonRef:
        signals, controllers, tasks, datasets, switches, fcis, segments = loadFromExcelExp(network_model, allowed_misses)
        for i in range(0,len(segments)):
            segments[i].occ=0
        Ref(fcis)
        
        # ButtonOcc:
        #global signals, controllers, tasks, datasets, switches, fcis, segments
        calculateSegmentsOccupancyExp(fcis, segments)
        net_occ = networkOccupancy(segments)

        exportResultsToExcelExp(fcis, network_model, allowed_misses, segments)
#'''

'''
for network_model in range(1, 5):
    for allowed_misses in range(1, 2):
        # reference 
        # ButtonRef:
        signals, controllers, tasks, datasets, switches, fcis, segments = loadFromExcelExp(network_model, allowed_misses)
        for i in range(0,len(segments)):
            segments[i].occ=0
        times, time_schedule = OptimalExp(fcis, signals)
        
        # ButtonOcc:
        #global signals, controllers, tasks, datasets, switches, fcis, segments
        calculateSegmentsOccupancyExp(fcis, segments)
        net_occ = networkOccupancy(segments)

        exportResultsToExcelExp(fcis, network_model, allowed_misses, segments)
'''