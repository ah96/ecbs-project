from classes import *
from Preprocessing import *
from main import Ref, OptimalExp, calculateSegmentsOccupancyExp, networkOccupancy, exportResultsToExcelExp

sample_size = 30

network_model = 1

#'''
for allowed_misses in range(0, 2):
    for resend in range(0, 2):
        for loss in range(1, 11):
            loss_rate = loss / 100
            for sample in range(0, sample_size):
                signals, controllers, tasks, datasets, switches, fcis, segments = loadFromExcelExp(network_model, allowed_misses)
                for i in range(0,len(segments)):
                    segments[i].occ=0
                times, time_schedule = OptimalExp(fcis, signals)
                
                # ButtonOcc:
                #global signals, controllers, tasks, datasets, switches, fcis, segments
                calculateSegmentsOccupancyExp(fcis, segments)
                net_occ = networkOccupancy(segments)

                exportResultsToExcelExp(fcis, network_model, allowed_misses, segments)
#'''
