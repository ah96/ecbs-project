from classes import *
from Preprocessing import *
from main import Ref, OptimalExp, calculateSegmentsOccupancyExp, networkOccupancy, exportResultsToExcelExp, ButtonOptimalWithLossExp

sample_size = 2

network_model = 1

#'''
for allowed_misses in range(0, 2):
    #signals, controllers, tasks, datasets, switches, fcis, segments = loadFromExcelExp(network_model, allowed_misses)
    for resend in range(0, 2):
        for loss in range(1, 2):
            loss_rate = loss / 100
            for sample in range(0, sample_size):
                print('sample: ', sample)
                ButtonOptimalWithLossExp(network_model, allowed_misses, loss_rate, resend, sample)
#'''
