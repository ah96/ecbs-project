from classes import *
from Preprocessing import *
from main import Ref, OptimalExp, calculateSegmentsOccupancyExp, networkOccupancy, exportResultsToExcelExp, ButtonOptimalWithLossExp

sample_size = 30

network_model = 1

#'''
for allowed_misses in range(0, 2):
    print('allowed_misses: ', allowed_misses)
    #signals, controllers, tasks, datasets, switches, fcis, segments = loadFromExcelExp(network_model, allowed_misses)
    for loss in range(1, 11):
        loss_rate = loss / 100
        print('loss: ', loss_rate)
        for sample in range(0, sample_size):
            print('sample: ', sample)
            ButtonOptimalWithLossExp(network_model, allowed_misses, loss_rate, sample)
    print('\n')        
#'''    print('\n')
