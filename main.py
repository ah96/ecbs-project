import copy

from classes import *
from Preprocessing import *

import itertools
#from math import comb - supported from python3.8

from operator import attrgetter
import operator as op
from functools import reduce

from tkinter import *

import random

segments_occupancies = [0.0] * 13

occToSbtrct = [0] * 13

MAX_PACKAGE_SIZE = 1500

RESEND = 0

# different methods for calculating number of combinations - give same results
def ncr(n, r):
    r = min(r, n-r)
    numer = reduce(op.mul, range(n, n-r, -1), 1)
    denom = reduce(op.mul, range(1, r+1), 1)
    return numer // denom  # or / in Python 2

from scipy.special import comb

def nCr(n, r):
  f = math.factorial
  return f(n) / f(r) / f(n - r)


# converts list to list of lists
def l2lol(lst): 
  return [[el] for el in lst] 

# Next-Fit algorithm
# Fills packages in the reference case
# datasets is array of datasets to be packed
def NF(datasets):
  # create array of all signals to be packed
  signals = []
  # create array of all paths for packets
  paths = []
  for data in datasets:
    signals+=data.signals
    paths.append(data.path)
  # create first package
  p=Package(paths)
  # create list of all packages and assign first package
  packages=[p]
  # j is package counter
  j=0
  for i in range(0, len(signals)):
    # check if signal fits to the package
    # if it fits then put it inside
    if(signals[i].size+packages[j].size <=MAX_PACKAGE_SIZE):
      packages[j].add_signal(signals[i])
    # if it does not fit in package then create new one
    else:
      pnew = Package(paths)
      pnew.add_signal(signals[i])
      packages.append(pnew)
      j+=1
  return packages 

# Determines the reference case schedule of packing for each FCI
def Ref(FCIs):
  for i in range(0, len(FCIs)):
    # package creation times within FCI
    times = []
    for ds in FCIs[i].datasets:
      times += ds.ti
    times = sorted(times,reverse=False)
    times = list(dict.fromkeys(times))
    time_schedule = []
    for time in times:
      # list of datasets sent in this time moment
      sent = []
      for ds in FCIs[i].datasets:
        # check if dataset is sent in this time moment
        if time in ds.ti:
          # add dataset to the list
          sent.append(ds)
      # all datasets will be sent separately
      package_type = l2lol(sent)
      # list of packages
      packages = []
      for j in range(0, len(package_type)):
        # perform packing
        subpackages = NF(package_type[j]) 
        packages += subpackages
      time_schedule.append(packages)
    # assign package sending schedule to the FCI
    FCIs[i].schedule(times,time_schedule)

# function that creates list of all combinations of packing given datasets ds
def packingtypes(ds):
  dsc = ds.copy()
  lst = []
  lst.append(ds)
  lotypes = []
  lotypes.append(lst)
  # list of all packing combinations
  combinations = []
  for i in range(1, int(len(ds)/2)+1):
    for c in itertools.combinations(ds, i):
      combinations.append(list(c))
  if len(ds)%2==0:
    x = int(nCr(len(ds),int(len(ds)/2))/2)
    del combinations[len(combinations)-x:len(combinations)]
  for l in combinations:
        lista = []
        lista.append(l.copy())
        for i in l:
          dsc.remove(i)
        k = dsc.copy()
        lista.append(k.copy())
        lotypes.append(lista.copy())
        dsc+=l
  lotypes.append(l2lol(ds))
  return lotypes


# Sort class instances by size in descending order
def sort_desc(objects):
  return sorted(objects,key=lambda x: x.size,reverse=True)


# Cost function
def cost_fun(packages):
  # cost function value
  res = 0
  for package in packages:
    # segments over which package needs to be sent 
    segs = []
    # exclude duplicate segments
    for path in package.paths:
      for segment in path:
        if(not (segment in segs)):
          segs.append(segment)
    # value is calculated as package size multiplied by the number of segments
    res += len(segs)*package.size
  return res


# Bin-packing algorithm
# Best-Fit Decreasing 
def BFD(pt):
  # all signals to be packed
  signals = []
  # all paths for packets
  paths = []
  
  for k in range(0,len(pt)):
    signals_to_send = []
    
    # Do not send signals that are allowed to be missed
    for i in range(0,len(pt[k].signals)):         
      if(pt[k].signals[i].miss_left==0):
        signals_to_send.append(pt[k].signals[i])
        # reset the number of allowed misses
        pt[k].signals[i].miss_left = pt[k].signals[i].num_all_miss       
      else:
        # decrease the number of allowed misses if signal is not sent
        pt[k].signals[i].miss_left -= 1
    
    signals+=signals_to_send
    paths.append(pt[k].path)
  
  # list of packages
  packages = []
  # create first package
  if(len(signals) > 0):
    p=Package(paths)
    # list of all packages
    packages.append(p)
    # sort signals by size in descending order
    DSD=sort_desc(signals)
    for i in range(0, len(DSD)):
      # sort already created packages by size in descending order
      PSD=sort_desc(packages)
      for j in range(0, len(PSD)):
        fit=0
        # check if signal fits to the package
        if(DSD[i].size+PSD[j].size <= MAX_PACKAGE_SIZE):
          PSD[j].add_signal(DSD[i])
          # if fits continue with the next signal
          # else try with the next package
          fit=1
          break
      # if it does not fit in any existing package then create new one
      if(fit==0):
        pnew = Package(paths)
        pnew.add_signal(DSD[i])
        packages.append(pnew)
  return packages

# Main part of the algorithm
# Function that updates the packing schedule and content of all packages in each FCI
def Optimal(FCIs):
  times_global = []
  time_schedule_global = []
  global signals
  sum_of_cfuns_original = 0
  for i in range(0, len(FCIs)):
    # package creation times
    times = []
    for ds in FCIs[i].datasets:
      times += ds.ti
    times = sorted(times,reverse=False)
    times = list(dict.fromkeys(times))
    time_schedule = []
    for time in times:
      # list of datasets sent in this time moment
      sent = []
      for ds in FCIs[i].datasets:
        # check if dataset is sent in this time moment
        if time in ds.ti:
          # add dataset to the list
          sent.append(ds)
      # all possible packing type combinations
      list_of_package_types = packingtypes(sent)
      # all possible sets of packages
      lopackages = []
      # list of cost functions values for each set of packages 
      cfuns = []
      temp = []
      for w in range(0, len(signals)):
        temp.append(signals[w].miss_left)
      for package_type in list_of_package_types:
        for w in range(0, len(signals)):
          signals[w].miss_left = temp[w]
        # list of packages for the specific type
        packages = []
        for j in range(0, len(package_type)):
          # perform bin-packing
          subpackages = BFD(package_type[j])
          packages += subpackages
        lopackages.append(packages)
        cfuns.append(cost_fun(packages))
      # find set with minimal cost function value
      mini = cfuns.index(min(cfuns))
      sum_of_cfuns_original += cfuns[mini]
      #print('mini: ', mini)
      # list of pakets (type Package) that need to be sent in time moment "time"
      best = lopackages[mini]
      time_schedule.append(best)
    # assign package sending schedule to the FCI
    FCIs[i].schedule(times,time_schedule)

    times_global.append(times)
    time_schedule_global.append(time_schedule)

  print('sum_of_cfuns_original: ', sum_of_cfuns_original)

  return times_global, time_schedule_global


# Main part of the algorithm
# Function that updates the packing schedule and content of all packages in each FCI
def OptimalExp(FCIs, signals):
  times_global = []
  time_schedule_global = []
  sum_of_cfuns_original = 0
  for i in range(0, len(FCIs)):
    # package creation times
    times = []
    for ds in FCIs[i].datasets:
      times += ds.ti
    times = sorted(times,reverse=False)
    times = list(dict.fromkeys(times))
    time_schedule = []
    for time in times:
      # list of datasets sent in this time moment
      sent = []
      for ds in FCIs[i].datasets:
        # check if dataset is sent in this time moment
        if time in ds.ti:
          # add dataset to the list
          sent.append(ds)
      # all possible packing type combinations
      list_of_package_types = packingtypes(sent)
      # all possible sets of packages
      lopackages = []
      # list of cost functions values for each set of packages 
      cfuns = []
      temp = []
      for w in range(0, len(signals)):
        temp.append(signals[w].miss_left)
      for package_type in list_of_package_types:
        for w in range(0, len(signals)):
          signals[w].miss_left = temp[w]
        # list of packages for the specific type
        packages = []
        for j in range(0, len(package_type)):
          # perform bin-packing
          subpackages = BFD(package_type[j])
          packages += subpackages
        lopackages.append(packages)
        cfuns.append(cost_fun(packages))
      # find set with minimal cost function value
      mini = cfuns.index(min(cfuns))
      sum_of_cfuns_original += cfuns[mini]
      #print('mini: ', mini)
      # list of pakets (type Package) that need to be sent in time moment "time"
      best = lopackages[mini]
      time_schedule.append(best)
    # assign package sending schedule to the FCI
    FCIs[i].schedule(times,time_schedule)

    times_global.append(times)
    time_schedule_global.append(time_schedule)

  #print('sum_of_cfuns_original: ', sum_of_cfuns_original)

  return times_global, time_schedule_global
    

# functions that calculates segments' occupancy
def calculateSegmentsOccupancy(FCIs):
  global segments
  # set occupancy of all segments to zero
  for i in range(0,len(segments)):
    #print('segments[i].occ: ', segments[i].occ)
    segments[i].occ = -occToSbtrct[i]
    #print('segments[i].occ: ', segments[i].occ)
    #print('\n')

  # get the execution time from the GUI input
  execTime = int(e.get())

  num_of_paths = 0
  num_of_traversed_segments = 0
  total_occ = 0

  for i in range(0, len(segments)):
    print('segments[' + str(i) + '].occ:', segments[i].occ)
  print('\n')

  for i in range(0, len(segments_occupancies)):
    #print('segments_occupancies[' + str(i) + ']:', segments_occupancies[i])
    segments_occupancies[i] = -occToSbtrct[i]
  #print('\n')

  counter = 0

  # loop that goes through all FCIs and calculates occupancy
  for fci in FCIs:
    # calculate num. of times the calculation will performed (num. of times the FCIs packing behaviour in its hyperperiod will be repeated)
    N = math.floor(execTime / fci.hyperperiod)
    #print('N: ', N)
    # pl - packet list in one time moment
    for pl in fci.timeschedule:
      #print('len(pl): ', len(pl))
      # going through packets in the packet list
      for p in pl:
        segs = []
        # exclude duplicate segments for packet p - provjeriti validnost, mozda ne treba duplikate iskljucivati ako se paket salje kroz vise pathova
        #print('len(p.paths): ', len(p.paths))
        for path in p.paths:
          #print('len(path): ',len(path))
          num_of_paths += 1
          for segment in path:
            if(not (segment in segs)):
              segs.append(segment)
              num_of_traversed_segments += 1
        for s in segs:
          # the same occupancy will be generated N times
          occ_before = s.occ
          s.occupancy(N*p.size)
          occ_after = s.occ
          occ_diff = occ_after - occ_before
          if occ_diff != N*p.size or s not in segments:
            print('Anomaly detected!!!!')
          total_occ += N*p.size
          segments_occupancies[s.ID - 1] += N*p.size
          
          """
          if fci.ID == 1 and counter < 10:
            print('fci_' + str(fci.ID) + ':')
            sum_of_occ = 0
            for i in range(0, len(segments)):
              print('segments[' + str(i) + '].occ:', segments[i].occ)
              sum_of_occ += segments[i].occ
            print('sum_of_occ: ', sum_of_occ)
            print('total_occ: ', total_occ)
            print('N*p.size: ', N*p.size)
            print('s.ID: ', s.ID)
            print('\n')
            counter += 1
          """

          #print('total_occ: ', total_occ)
    #print('\n')
    """
    if fci.ID == 1:
      print('fci_' + str(fci.ID) + ':')
      sum_of_occ = 0
      for i in range(0, len(segments)):
        print('segments[' + str(i) + '].occ:', segments[i].occ)
        sum_of_occ += segments[i].occ
      print('sum_of_occ: ', sum_of_occ)
      print('total_occ: ', total_occ)
      print('\n')
    """

    # calculate network occupancy in time moments between the N-multiple of the fci hyperperiod and the execution time
    Sum = N * fci.hyperperiod + fci.times[0]
    i = 1
    while(Sum <= execTime):
      for p in fci.timeschedule[i]:
        segs = []
        # exclude duplicate segments for packet p - provjeriti validnost, mozda ne treba duplikate iskljucivati ako se paket salje kroz vise pathova
        for path in p.paths:
          num_of_paths += 1
          for segment in path:
            if (not (segment in segs)):
              segs.append(segment)
              num_of_traversed_segments += 1
        for s in segs:
          occ_before = s.occ
          s.occupancy(p.size)
          total_occ += p.size
          segments_occupancies[s.ID - 1] += p.size
          occ_after = s.occ
          occ_diff = occ_after - occ_before
          if occ_diff != p.size or s not in segments:
            print('Anomaly detected!!!!')
      Sum += fci.times[i]
      i += 1

    """
    print('fci_' + str(fci.ID) + ':')
    sum_of_occ = 0
    for i in range(0, len(segments)):
      print('segments[' + str(i) + '].occ:', segments[i].occ)
      sum_of_occ += segments[i].occ
    print('sum_of_occ: ', sum_of_occ)
    print('total_occ: ', total_occ)
    print('\n')
    """

  '''
  print('Total:')
  sum_of_occ = 0
  for i in range(0, len(segments)):
    print('segments[' + str(i) + '].occ:', segments[i].occ)
    sum_of_occ += segments[i].occ
  print('sum_of_occ: ', sum_of_occ)
  print('total_occ: ', total_occ)
  print('num_of_paths: ', num_of_paths)
  print('num_of_traversed_segments: ', num_of_traversed_segments)
  print('\n')
  '''



  # functions that calculates segments' occupancy
def calculateSegmentsOccupancyExp(FCIs, segments):
  # set occupancy of all segments to zero
  for i in range(0,len(segments)):
    #print('segments[i].occ: ', segments[i].occ)
    segments[i].occ = -occToSbtrct[i]
    #print('segments[i].occ: ', segments[i].occ)
    #print('\n')

  # get the execution time from the GUI input
  execTime = 9000

  num_of_paths = 0
  num_of_traversed_segments = 0
  total_occ = 0

  '''
  for i in range(0, len(segments)):
    print('segments[' + str(i) + '].occ:', segments[i].occ)
  print('\n')
  '''

  for i in range(0, len(segments_occupancies)):
    #print('segments_occupancies[' + str(i) + ']:', segments_occupancies[i])
    segments_occupancies[i] = -occToSbtrct[i]
  #print('\n')

  counter = 0

  # loop that goes through all FCIs and calculates occupancy
  for fci in FCIs:
    # calculate num. of times the calculation will performed (num. of times the FCIs packing behaviour in its hyperperiod will be repeated)
    N = math.floor(execTime / fci.hyperperiod)
    #print('N: ', N)
    # pl - packet list in one time moment
    for pl in fci.timeschedule:
      #print('len(pl): ', len(pl))
      # going through packets in the packet list
      for p in pl:
        segs = []
        # exclude duplicate segments for packet p - provjeriti validnost, mozda ne treba duplikate iskljucivati ako se paket salje kroz vise pathova
        #print('len(p.paths): ', len(p.paths))
        for path in p.paths:
          #print('len(path): ',len(path))
          num_of_paths += 1
          for segment in path:
            if(not (segment in segs)):
              segs.append(segment)
              num_of_traversed_segments += 1
        for s in segs:
          # the same occupancy will be generated N times
          occ_before = s.occ
          s.occupancy(N*p.size)
          occ_after = s.occ
          occ_diff = occ_after - occ_before
          if occ_diff != N*p.size or s not in segments:
            print('Anomaly detected!!!!')
          total_occ += N*p.size
          segments_occupancies[s.ID - 1] += N*p.size
          
          """
          if fci.ID == 1 and counter < 10:
            print('fci_' + str(fci.ID) + ':')
            sum_of_occ = 0
            for i in range(0, len(segments)):
              print('segments[' + str(i) + '].occ:', segments[i].occ)
              sum_of_occ += segments[i].occ
            print('sum_of_occ: ', sum_of_occ)
            print('total_occ: ', total_occ)
            print('N*p.size: ', N*p.size)
            print('s.ID: ', s.ID)
            print('\n')
            counter += 1
          """

          #print('total_occ: ', total_occ)
    #print('\n')
    """
    if fci.ID == 1:
      print('fci_' + str(fci.ID) + ':')
      sum_of_occ = 0
      for i in range(0, len(segments)):
        print('segments[' + str(i) + '].occ:', segments[i].occ)
        sum_of_occ += segments[i].occ
      print('sum_of_occ: ', sum_of_occ)
      print('total_occ: ', total_occ)
      print('\n')
    """

    # calculate network occupancy in time moments between the N-multiple of the fci hyperperiod and the execution time
    Sum = N * fci.hyperperiod + fci.times[0]
    i = 1
    while(Sum <= execTime):
      for p in fci.timeschedule[i]:
        segs = []
        # exclude duplicate segments for packet p - provjeriti validnost, mozda ne treba duplikate iskljucivati ako se paket salje kroz vise pathova
        for path in p.paths:
          num_of_paths += 1
          for segment in path:
            if (not (segment in segs)):
              segs.append(segment)
              num_of_traversed_segments += 1
        for s in segs:
          occ_before = s.occ
          s.occupancy(p.size)
          total_occ += p.size
          segments_occupancies[s.ID - 1] += p.size
          occ_after = s.occ
          occ_diff = occ_after - occ_before
          if occ_diff != p.size or s not in segments:
            print('Anomaly detected!!!!')
      Sum += fci.times[i]
      i += 1

    """
    print('fci_' + str(fci.ID) + ':')
    sum_of_occ = 0
    for i in range(0, len(segments)):
      print('segments[' + str(i) + '].occ:', segments[i].occ)
      sum_of_occ += segments[i].occ
    print('sum_of_occ: ', sum_of_occ)
    print('total_occ: ', total_occ)
    print('\n')
    """

  '''
  print('Total:')
  sum_of_occ = 0
  for i in range(0, len(segments)):
    print('segments[' + str(i) + '].occ:', segments[i].occ)
    sum_of_occ += segments[i].occ
  print('sum_of_occ: ', sum_of_occ)
  print('total_occ: ', total_occ)
  print('num_of_paths: ', num_of_paths)
  print('num_of_traversed_segments: ', num_of_traversed_segments)
  print('\n')
  '''


# calculate total network occupancy as the sum of the network occupancy of all segments
def networkOccupancy(segments):
  list = []
  for s in segments:
    list.append(s.occ)
  return sum(list)

# find and return the biggest hyperperiod among the FCIs
def optimization_time(fcis):
  time=[]
  for fci in fcis:
    time.append(max(fci.times))
  return max(time)
  
# find and return the length of the longest list in the list of lists
def find_max_list_len(lista):
    list_len = [len(i) for i in lista]
    return max(list_len)

# function that writes results to the Excel
def exportResultsToExcel(fcis, loss=False):
  global segments
  # create Results.xslx Excel file
  if loss == False:
    writer = pd.ExcelWriter(r'Results.xlsx', engine='openpyxl')
  else:
    writer = pd.ExcelWriter(r'Results_with_loss.xlsx', engine='openpyxl')
  # loop that goes through the FCIs
  for i in range(0, len(fcis)):
    content = [] # content to be written
    for j in range(0, len(fcis[i].timeschedule)):
      temp = [fcis[i].times[j]] # packing moments
      temp.append(len(fcis[i].timeschedule[j])) # number of packets
      for k in range(0, len(fcis[i].timeschedule[j])):
        temp.append(fcis[i].timeschedule[j][k].size) # packet's sizes
        IDs = []
        for h in range(0, len(fcis[i].timeschedule[j][k].signals)):
          IDs.append(fcis[i].timeschedule[j][k].signals[h].ID) # IDs of signals in the packets
        temp.append(IDs)
      content.append(temp)
    length = find_max_list_len(content)
    #print(length)
    packet_num = int((length-2)/2)
    string = ['Time moments']
    string.append('Number of packets')
    for l in range(0, packet_num):
      string.append('Packet ' + str(l+1) + ' size (B)')
      string.append('Packet ' + str(l+1) + ' signals')    
    df = pd.DataFrame(content)
    df.to_excel(writer, sheet_name='FCI' + str(i+1), index=False, header=string)

  # write the occupancy of the segments and total network on the last sheet
  content = []
  suma = 0
  for i in range(0, len(segments)):
    #print('segments[i].occ: ', segments[i].occ)
    temp = ['Segment ' + str(i+1)]

    if loss == False:
      suma +=  segments[i].occ
      temp.append(segments[i].occ)

    else:
      print('segments_occupancies[' + str(i) + ']: ', segments_occupancies[i])
      suma += segments_occupancies[i]
      temp.append(segments_occupancies[i])

    content.append(temp)
  content.append(['Total network occupancy', suma])
  df = pd.DataFrame(content)
  df.to_excel(writer, sheet_name='Network occupancy', index=False, header=['Segments', 'Network occupancy per segments (B)'])

  writer.save()

  print('\n')



 # function that writes results to the Excel
def exportResultsToExcelExp(fcis, network_model, allowed_misses, segments):
  # create Results.xslx Excel file
  writer = pd.ExcelWriter(r'Results_model_' + str(network_model) + '_allowed_misses_' + str(allowed_misses) + '.xlsx', engine='openpyxl')
  # loop that goes through the FCIs
  for i in range(0, len(fcis)):
    content = [] # content to be written
    for j in range(0, len(fcis[i].timeschedule)):
      temp = [fcis[i].times[j]] # packing moments
      temp.append(len(fcis[i].timeschedule[j])) # number of packets
      for k in range(0, len(fcis[i].timeschedule[j])):
        temp.append(fcis[i].timeschedule[j][k].size) # packet's sizes
        IDs = []
        for h in range(0, len(fcis[i].timeschedule[j][k].signals)):
          IDs.append(fcis[i].timeschedule[j][k].signals[h].ID) # IDs of signals in the packets
        temp.append(IDs)
      content.append(temp)
    length = find_max_list_len(content)
    #print(length)
    packet_num = int((length-2)/2)
    string = ['Time moments']
    string.append('Number of packets')
    for l in range(0, packet_num):
      string.append('Packet ' + str(l+1) + ' size (B)')
      string.append('Packet ' + str(l+1) + ' signals')    
    df = pd.DataFrame(content)
    df.to_excel(writer, sheet_name='FCI' + str(i+1), index=False, header=string)

  # write the occupancy of the segments and total network on the last sheet
  content = []
  suma = 0
  for i in range(0, len(segments)):
    #print('segments[i].occ: ', segments[i].occ)
    temp = ['Segment ' + str(i+1)]

    suma +=  segments[i].occ
    temp.append(segments[i].occ)

    content.append(temp)
  content.append(['Total network occupancy', suma])
  df = pd.DataFrame(content)
  df.to_excel(writer, sheet_name='Network occupancy', index=False, header=['Segments', 'Network occupancy per segments (B)'])

  writer.save()

  print('\n')


 # function that writes results to the Excel
def exportResultsToExcelExpLoss(fcis, allowed_misses, loss_rate, resend, sample):
  # create Results.xslx Excel file
  writer = pd.ExcelWriter(r'Results' + '_allowed_misses_' + str(allowed_misses) + '_resend_' + str(resend) + '_loss_' + str(int(100*loss_rate)) + '_sample_' + str(sample) + '.xlsx', engine='openpyxl')
  # loop that goes through the FCIs
  for i in range(0, len(fcis)):
    content = [] # content to be written
    for j in range(0, len(fcis[i].timeschedule)):
      temp = [fcis[i].times[j]] # packing moments
      temp.append(len(fcis[i].timeschedule[j])) # number of packets
      for k in range(0, len(fcis[i].timeschedule[j])):
        temp.append(fcis[i].timeschedule[j][k].size) # packet's sizes
        IDs = []
        for h in range(0, len(fcis[i].timeschedule[j][k].signals)):
          IDs.append(fcis[i].timeschedule[j][k].signals[h].ID) # IDs of signals in the packets
        temp.append(IDs)
      content.append(temp)
    length = find_max_list_len(content)
    #print(length)
    packet_num = int((length-2)/2)
    string = ['Time moments']
    string.append('Number of packets')
    for l in range(0, packet_num):
      string.append('Packet ' + str(l+1) + ' size (B)')
      string.append('Packet ' + str(l+1) + ' signals')    
    df = pd.DataFrame(content)
    df.to_excel(writer, sheet_name='FCI' + str(i+1), index=False, header=string)

  # write the occupancy of the segments and total network on the last sheet
  content = []
  suma = 0
  for i in range(0, len(segments_occupancies)):
    #print('segments[i].occ: ', segments[i].occ)
    temp = ['Segment ' + str(i+1)]

    suma += segments_occupancies[i]
    temp.append(segments_occupancies[i])

    content.append(temp)
  content.append(['Total network occupancy', suma])
  df = pd.DataFrame(content)
  df.to_excel(writer, sheet_name='Network occupancy', index=False, header=['Segments', 'Network occupancy per segments (B)'])

  writer.save()

  #print('\n')    


# defines the behaviour of GUI button for calculating the network occupancy
# prints the occupancy to the label
def ButtonOcc():
  global signals, controllers, tasks, datasets, switches, fcis, segments
  calculateSegmentsOccupancy(fcis)
  e1.delete(0, END)
  Len = 10 - len(str(networkOccupancy(segments))) - 1
  spaces = str(' ') * Len
  e1.insert(0, str(networkOccupancy(segments)) + spaces + 'B')

# defines the behaviour of GUI button for running the reference case
# sets occupancy of every segment to zero and runs the reference case
def ButtonRef():
  global signals, controllers, tasks, datasets, switches, fcis, segments
  signals, controllers, tasks, datasets, switches, fcis, segments = loadFromExcel()
  for i in range(0,len(segments)):
    segments[i].occ=0
  Ref(fcis)

# defines the behaviour of GUI button for running the proposed approach
# sets occupancy of every segment to zero and runs the proposed algorithm
def ButtonOptimal():
  global signals, controllers, tasks, datasets, switches, fcis, segments
  signals, controllers, tasks, datasets, switches, fcis, segments = loadFromExcel()
  for i in range(0,len(segments)):
    segments[i].occ=0
  times, time_schedule = Optimal(fcis)



# Main part of the algorithm
# Function that updates the packing schedule and content of all packages in each FCI
def OptimalWithLoss(FCIs, times_to_lose, packets_to_lose, packets_to_lose_indices, times_original, time_schedule_original, datasets):
  times_global_new = []
  time_schedule_global_new = []

  global signals, segments, switches, controllers

  num_of_original_packets = 0
  sum_of_sizes_of_original_packets = 0

  num_of_new_packets = 0
  sum_of_sizes_of_new_packets = 0

  sum_of_cfuns_new = 0

  for i in range(0, len(FCIs)):
    #print(str(i) + '. FCI:\n')
    #print('times_to_lose[' + str(i) + ']: ', times_to_lose[i])
    #print('packets_to_lose[' + str(i) + ']: ', packets_to_lose[i])
    #print('FCIs[' + str(i) + '].times: ', FCIs[i].times)
    #print('\n')

    packet_lost_in_this_fci_index = 0
    times_local_new = []
    time_schedule_local_new = []
    lost = False

    for j in range(0, len(FCIs[i].times)):
      #print('i: ', i)
      #print('j: ', j)
      #print('FCIs[' + str(i) + '].times[' + str(j) + ']: ', FCIs[i].times[j])
      #print('\n')

      # calculate number and sum of sizes of original packets
      num_of_original_packets += len(FCIs[i].timeschedule[j])
      for packet in FCIs[i].timeschedule[j]:
        sum_of_sizes_of_original_packets += packet.size

      # if critical packet was lost in previous time moment
      if lost == True:
        # time moment in which the packet was lost
        time_moment_of_packet_lost = FCIs[i].times[j-1] # or time_moment = times_to_lose[packet_lost_in_this_fci_index]
        #print('time_moment of a lost packet: ', time_moment)
        #print('\n')

        current_time_moment = FCIs[i].times[j]

        # packet that is lost
        packet_lost = packets_to_lose[i][packet_lost_in_this_fci_index]
        #print('packet_lost: ', packet_lost)
        #print('\n')
        #print('packet_lost.period: ', packet_lost.period)
        #print('\n')

        # find a path of the lost packet
        lostPckgPath = []
        for path in packet_lost.paths:
          for segment in path:
            if (not (segment in lostPckgPath)):
              lostPckgPath.append(segment)

        # extract a switch-tree from the path
        switchPath = []
        for sgmnt in lostPckgPath:
          for swtch in switches:
            if ( (type(swtch) == type(sgmnt.node1) and swtch == sgmnt.node1) or (type(swtch) == type(sgmnt.node2) and swtch == sgmnt.node2) ):
              if swtch not in switchPath:
                switchPath.append(swtch)
              else:
                for sw_ind, o in enumerate(switchPath):
                  if o == swtch:
                    del switchPath[sw_ind]
                    switchPath.append(swtch)
                    break

        # select random switch to drop a packet
        randomIndex = random.randint(0,len(switchPath)-1)
        #swtchToDropPckg = switchPath[randomIndex]
        switchPath = switchPath[randomIndex:]

        # reduce the occupancy of segments after swtchToDropPckg
        for seg in lostPckgPath:
          if ( type(seg.node2) == type(seg.node1) ):
            #check if both switches are in drop zone
            dropZone = 0
            for swLeft in switchPath:
              if seg.node1 == swLeft:
                dropZone += 1
              elif seg.node2 == swLeft:
                dropZone += 1
            if dropZone == 2:
              occToSbtrct[seg.ID-1] += packet_lost.size
          for cntrlID in switchPath[-1].controllers:
            cntrl = next((x for x in controllers if x.ID == cntrlID), None)
            if ( (type(cntrl) == type(seg.node1) and cntrl == seg.node1) or (type(cntrl) == type(seg.node2) and cntrl == seg.node2)  ):
              occToSbtrct[seg.ID - 1] += packet_lost.size


        signals_ID = []
        for signal in packet_lost.signals:
          signals_ID.append(signal.ID)
        #print('signals_IDs_in_packet_lost: ', signals_ID)
        #print('\n')

        # find packets originally sent at this time moment
        packets_originally_sent = FCIs[i].timeschedule[j] # or packets_originally_sent = time_schedule_original[i][j]
        #print('packets_originally_sent: ', packets_originally_sent)
        #print('\n')
        periods_ = []
        for packet in packets_originally_sent:
          periods_.append(packet.period)
        #print('periods_of_packets_originally_sent: ', periods_)
        #print('\n')
        signals_ID = []
        for packet in packets_originally_sent:
          list_temp = []
          for signal in packet.signals:
            list_temp.append(signal.ID)
          signals_ID.append(list_temp)
        #print('signals_IDs_in_packets_originally_sent: ', signals_ID)
        #print('\n')

        # increase this variable
        packet_lost_in_this_fci_index += 1

        lost = False

        if RESEND == 0:
          # unpacking
          #print('packet_lost.signals: ', packet_lost.signals)
          #print('\n')
          
          signals_to_send_from_packet_lost = packet_lost.signals
          signals_to_send_from_other_packets = []

          for k in range(0, len(packets_originally_sent)):
            for l in range(0, len(packets_originally_sent[k].signals)):
                signals_to_send_from_other_packets.append(packets_originally_sent[k].signals[l])

          
          # set the all misses of signals with max num of allowed miss to 0
          for s in signals_to_send_from_packet_lost:
            if s.miss_left == s.num_all_miss:
              s.miss_left = 0    

          for s in signals_to_send_from_other_packets:
            if s.miss_left == s.num_all_miss:
              s.miss_left = 0      

          # part of the code from the original Optimal() function that does packing for one time moment
          # getting datasets
          # making a new list of datasets sent in this time moment
          sent = []

          indices_of_found_dataset_in_datasets_list = []
          
          # finding datasets for packet_lost          
          for k in range(0, len(signals_to_send_from_packet_lost)):
            for l in range(0, len(FCIs[i].datasets)):
              # if signal is in that dataset
              if (signals_to_send_from_packet_lost[k] in FCIs[i].datasets[l].signals) and (time_moment_of_packet_lost in FCIs[i].datasets[l].ti):
                if l not in indices_of_found_dataset_in_datasets_list:
                  indices_of_found_dataset_in_datasets_list.append(l)
                  ds_new = copy.deepcopy(FCIs[i].datasets[l])
                  ds_new.signals = [signals_to_send_from_packet_lost[k]]
                  sent.append(ds_new)
                else:
                  index_of_dataset = indices_of_found_dataset_in_datasets_list.index(l)
                  if signals_to_send_from_packet_lost[k] not in sent[index_of_dataset].signals:
                    sent[index_of_dataset].signals.append(signals_to_send_from_packet_lost[k])

          # finding datasets for new packet
          for k in range(0, len(signals_to_send_from_other_packets)):
            for l in range(0, len(FCIs[i].datasets)):
              # if signal is in that dataset
              if (signals_to_send_from_other_packets[k] in FCIs[i].datasets[l].signals) and (current_time_moment in FCIs[i].datasets[l].ti):
                if l not in indices_of_found_dataset_in_datasets_list:
                  indices_of_found_dataset_in_datasets_list.append(l)
                  ds_new = copy.deepcopy(FCIs[i].datasets[l])
                  #ds_new.signals = [signals_to_send_from_other_packets[k]]
                  sent.append(ds_new)
                #else:
                #  index_of_dataset = indices_of_found_dataset_in_datasets_list.index(l)
                #  if signals_to_send_from_other_packets[k] not in sent[index_of_dataset].signals:
                #    sent[index_of_dataset].signals.append(signals_to_send_from_other_packets[k])

          #print('sent: ', sent)
          #print('\n')

          # all possible packing type combinations
          list_of_package_types = packingtypes(sent)
          # all possible sets of packages
          lopackages = []
          # list of cost functions values for each set of packages
          cfuns = []
          temp = []
          for w in range(0, len(signals)):
            temp.append(signals[w].miss_left)
          for package_type in list_of_package_types:
            for w in range(0, len(signals)):
              signals[w].miss_left = temp[w]
            # list of packages for the specific type
            packages = []
            for h in range(0, len(package_type)):
              # perform bin-packing
              subpackages = BFD(package_type[h])
              #print('subpackages: ', subpackages)
              packages += subpackages
            lopackages.append(packages)
            cfuns.append(cost_fun(packages))
          # find set with minimal cost function value
          mini = cfuns.index(min(cfuns))
          # list of pakets (type Package) that need to be sent in time moment "time"
          best = lopackages[mini]

          sum_of_cfuns_new += cfuns[mini]

          '''
          print('num_of_new_datasets: ', len(sent))
          print('\n')
          print('new_datasets: ', sent)
          print('\n')
          '''
          '''
          sent_ID = []
          for ds in sent:
            list_temp = []
            for signal in ds.signals:
              list_temp.append(signal.ID)
            sent_ID.append(list_temp)
              
          print('signals_in_new_datasets: ', sent_ID)
          print('\n')
          print('list_of_package_types: ', list_of_package_types)
          print('\n')
          print('all possible sets of packages: ', lopackages)
          print('\n')
          '''
          '''
          sent_ID_sets = []
          sent_sizes = []
          for package_set in lopackages:
            sent_ID = []
            sent_size = []
            for package in package_set:
              list_temp = []
              sent_size.append(package.size)
              for signal in package.signals:
                list_temp.append(signal.ID)
              sent_ID.append(list_temp)
            sent_ID_sets.append(sent_ID)
            sent_sizes.append(sent_size)
              
          print('signals in all possible sets of packages: ', sent_ID_sets)
          print('\n')
          print('package sizes in all possible sets of packages: ', sent_sizes)
          print('\n')
          print('cost_functions: ', cfuns)
          print('\n')
          print('mini: ', mini)
          print('\n')
          print('new_packets_sent: ', best)
          print('\n')
          '''

          signals_in_sent_packets = []
          for packet in best:
            list_temp = []
            for signal in packet.signals:
              list_temp.append(signal.ID)
            signals_in_sent_packets.append(list_temp)
          #print('signals_in_sent_packets: ', signals_in_sent_packets)
          #print('\n')

          times_local_new.append(FCIs[i].times[j])
          time_schedule_local_new.append(best)

        else:
          packets_originally_sent = FCIs[i].timeschedule[j]
          packets_to_send = packets_originally_sent
          packets_to_send.append(packet_lost)
          times_local_new.append(FCIs[i].times[j])
          time_schedule_local_new.append(packets_to_send)
      # if critical packet was not lost in previous time moment
      else:
        # just copy original timeschedule into a new one for this time moment
        times_local_new.append(FCIs[i].times[j])
        time_schedule_local_new.append(FCIs[i].timeschedule[j])

      # if critical packet is lost in this time moment
      if FCIs[i].times[j] in times_to_lose[i]:
        #print('this time moment ' + str(FCIs[i].times[j]) + ' is a lost packet time, and it is a time ' + str(FCIs[i].times[j]) + ' in a list of lost packets times of this FCI ' + str(times_to_lose[i]))
        #print('\n')
        lost = True
      # if critical packet is not lost in this time moment
      else:
        #print('this time moment ' + str(FCIs[i].times[j]) + ' is not a lost packet time')
        #print('\n')
        lost = False

      #print('\n\n\n')

    # calculate number and sum of sizes of new packets
    for j in range(0, len(time_schedule_local_new)):
      num_of_new_packets += len(time_schedule_local_new[j])
      for packet in time_schedule_local_new[j]:
        sum_of_sizes_of_new_packets += packet.size

    # ASSIGN A NEW PACKAGE SENDING SCHEDULE TO THE FCI
    FCIs[i].schedule(times_local_new, time_schedule_local_new)

    times_global_new.append(times_local_new)
    time_schedule_global_new.append(time_schedule_local_new)

  print('num_of_original_packets: ', num_of_original_packets)
  print('sum_of_sizes_of_original_packets: ', sum_of_sizes_of_original_packets)
  print('num_of_new_packets: ', num_of_new_packets)
  print('sum_of_sizes_of_new_packets: ', sum_of_sizes_of_new_packets)
  print('\n')

  print('sum_of_cfuns_new: ', sum_of_cfuns_new)
  print('\n')

  print("Reading timeschedule global variables:")
  num_of_new_packets = 0
  sum_of_sizes_of_new_packets = 0
  for i in range(0, len(time_schedule_global_new)):
    for j in range(0, len(time_schedule_global_new[i])):
        num_of_new_packets += len(time_schedule_global_new[i][j])
        for packet in time_schedule_global_new[i][j]:
          sum_of_sizes_of_new_packets += packet.size
  print('num_of_new_packets: ', num_of_new_packets)
  print('sum_of_sizes_of_new_packets: ', sum_of_sizes_of_new_packets)
  print('\n')

  return times_global_new, time_schedule_global_new





# Main part of the algorithm
# Function that updates the packing schedule and content of all packages in each FCI
def OptimalWithLossExp(FCIs, times_to_lose, packets_to_lose, packets_to_lose_indices, times_original, time_schedule_original, datasets, signals, segments, switches, controllers):
  times_global_new = []
  time_schedule_global_new = []

  num_of_original_packets = 0
  sum_of_sizes_of_original_packets = 0

  num_of_new_packets = 0
  sum_of_sizes_of_new_packets = 0

  sum_of_cfuns_new = 0

  for i in range(0, len(FCIs)):
    #print(str(i) + '. FCI:\n')
    #print('times_to_lose[' + str(i) + ']: ', times_to_lose[i])
    #print('packets_to_lose[' + str(i) + ']: ', packets_to_lose[i])
    #print('FCIs[' + str(i) + '].times: ', FCIs[i].times)
    #print('\n')

    packet_lost_in_this_fci_index = 0
    times_local_new = []
    time_schedule_local_new = []
    lost = False

    for j in range(0, len(FCIs[i].times)):
      #print('i: ', i)
      #print('j: ', j)
      #print('FCIs[' + str(i) + '].times[' + str(j) + ']: ', FCIs[i].times[j])
      #print('\n')

      # calculate number and sum of sizes of original packets
      num_of_original_packets += len(FCIs[i].timeschedule[j])
      for packet in FCIs[i].timeschedule[j]:
        sum_of_sizes_of_original_packets += packet.size

      # if critical packet was lost in previous time moment
      if lost == True:
        # time moment in which the packet was lost
        time_moment_of_packet_lost = FCIs[i].times[j-1] # or time_moment = times_to_lose[packet_lost_in_this_fci_index]
        #print('time_moment of a lost packet: ', time_moment)
        #print('\n')

        current_time_moment = FCIs[i].times[j]

        # packet that is lost
        packet_lost = packets_to_lose[i][packet_lost_in_this_fci_index]
        #print('packet_lost: ', packet_lost)
        #print('\n')
        #print('packet_lost.period: ', packet_lost.period)
        #print('\n')

        # find a path of the lost packet
        lostPckgPath = []
        for path in packet_lost.paths:
          for segment in path:
            if (not (segment in lostPckgPath)):
              lostPckgPath.append(segment)

        # extract a switch-tree from the path
        switchPath = []
        for sgmnt in lostPckgPath:
          for swtch in switches:
            if ( (type(swtch) == type(sgmnt.node1) and swtch == sgmnt.node1) or (type(swtch) == type(sgmnt.node2) and swtch == sgmnt.node2) ):
              if swtch not in switchPath:
                switchPath.append(swtch)
              else:
                for sw_ind, o in enumerate(switchPath):
                  if o == swtch:
                    del switchPath[sw_ind]
                    switchPath.append(swtch)
                    break

        # select random switch to drop a packet
        randomIndex = random.randint(0,len(switchPath)-1)
        #swtchToDropPckg = switchPath[randomIndex]
        switchPath = switchPath[randomIndex:]

        # reduce the occupancy of segments after swtchToDropPckg
        for seg in lostPckgPath:
          if ( type(seg.node2) == type(seg.node1) ):
            #check if both switches are in drop zone
            dropZone = 0
            for swLeft in switchPath:
              if seg.node1 == swLeft:
                dropZone += 1
              elif seg.node2 == swLeft:
                dropZone += 1
            if dropZone == 2:
              occToSbtrct[seg.ID-1] += packet_lost.size
          for cntrlID in switchPath[-1].controllers:
            cntrl = next((x for x in controllers if x.ID == cntrlID), None)
            if ( (type(cntrl) == type(seg.node1) and cntrl == seg.node1) or (type(cntrl) == type(seg.node2) and cntrl == seg.node2)  ):
              occToSbtrct[seg.ID - 1] += packet_lost.size


        signals_ID = []
        for signal in packet_lost.signals:
          signals_ID.append(signal.ID)
        #print('signals_IDs_in_packet_lost: ', signals_ID)
        #print('\n')

        # find packets originally sent at this time moment
        packets_originally_sent = FCIs[i].timeschedule[j] # or packets_originally_sent = time_schedule_original[i][j]
        #print('packets_originally_sent: ', packets_originally_sent)
        #print('\n')
        periods_ = []
        for packet in packets_originally_sent:
          periods_.append(packet.period)
        #print('periods_of_packets_originally_sent: ', periods_)
        #print('\n')
        signals_ID = []
        for packet in packets_originally_sent:
          list_temp = []
          for signal in packet.signals:
            list_temp.append(signal.ID)
          signals_ID.append(list_temp)
        #print('signals_IDs_in_packets_originally_sent: ', signals_ID)
        #print('\n')

        # increase this variable
        packet_lost_in_this_fci_index += 1

        lost = False

        if RESEND == 0:
          # unpacking
          #print('packet_lost.signals: ', packet_lost.signals)
          #print('\n')
          
          signals_to_send_from_packet_lost = packet_lost.signals
          signals_to_send_from_other_packets = []

          for k in range(0, len(packets_originally_sent)):
            for l in range(0, len(packets_originally_sent[k].signals)):
                signals_to_send_from_other_packets.append(packets_originally_sent[k].signals[l])

          
          # set the all misses of signals with max num of allowed miss to 0
          for s in signals_to_send_from_packet_lost:
            if s.miss_left == s.num_all_miss:
              s.miss_left = 0    

          for s in signals_to_send_from_other_packets:
            if s.miss_left == s.num_all_miss:
              s.miss_left = 0      

          # part of the code from the original Optimal() function that does packing for one time moment
          # getting datasets
          # making a new list of datasets sent in this time moment
          sent = []

          indices_of_found_dataset_in_datasets_list = []
          
          # finding datasets for packet_lost          
          for k in range(0, len(signals_to_send_from_packet_lost)):
            for l in range(0, len(FCIs[i].datasets)):
              # if signal is in that dataset
              if (signals_to_send_from_packet_lost[k] in FCIs[i].datasets[l].signals) and (time_moment_of_packet_lost in FCIs[i].datasets[l].ti):
                if l not in indices_of_found_dataset_in_datasets_list:
                  indices_of_found_dataset_in_datasets_list.append(l)
                  ds_new = copy.deepcopy(FCIs[i].datasets[l])
                  ds_new.signals = [signals_to_send_from_packet_lost[k]]
                  sent.append(ds_new)
                else:
                  index_of_dataset = indices_of_found_dataset_in_datasets_list.index(l)
                  if signals_to_send_from_packet_lost[k] not in sent[index_of_dataset].signals:
                    sent[index_of_dataset].signals.append(signals_to_send_from_packet_lost[k])

          # finding datasets for new packet
          for k in range(0, len(signals_to_send_from_other_packets)):
            for l in range(0, len(FCIs[i].datasets)):
              # if signal is in that dataset
              if (signals_to_send_from_other_packets[k] in FCIs[i].datasets[l].signals) and (current_time_moment in FCIs[i].datasets[l].ti):
                if l not in indices_of_found_dataset_in_datasets_list:
                  indices_of_found_dataset_in_datasets_list.append(l)
                  ds_new = copy.deepcopy(FCIs[i].datasets[l])
                  #ds_new.signals = [signals_to_send_from_other_packets[k]]
                  sent.append(ds_new)
                #else:
                #  index_of_dataset = indices_of_found_dataset_in_datasets_list.index(l)
                #  if signals_to_send_from_other_packets[k] not in sent[index_of_dataset].signals:
                #    sent[index_of_dataset].signals.append(signals_to_send_from_other_packets[k])

          #print('sent: ', sent)
          #print('\n')

          # all possible packing type combinations
          list_of_package_types = packingtypes(sent)
          # all possible sets of packages
          lopackages = []
          # list of cost functions values for each set of packages
          cfuns = []
          temp = []
          for w in range(0, len(signals)):
            temp.append(signals[w].miss_left)
          for package_type in list_of_package_types:
            for w in range(0, len(signals)):
              signals[w].miss_left = temp[w]
            # list of packages for the specific type
            packages = []
            for h in range(0, len(package_type)):
              # perform bin-packing
              subpackages = BFD(package_type[h])
              #print('subpackages: ', subpackages)
              packages += subpackages
            lopackages.append(packages)
            cfuns.append(cost_fun(packages))
          # find set with minimal cost function value
          mini = cfuns.index(min(cfuns))
          # list of pakets (type Package) that need to be sent in time moment "time"
          best = lopackages[mini]

          sum_of_cfuns_new += cfuns[mini]

          signals_in_sent_packets = []
          for packet in best:
            list_temp = []
            for signal in packet.signals:
              list_temp.append(signal.ID)
            signals_in_sent_packets.append(list_temp)
          #print('signals_in_sent_packets: ', signals_in_sent_packets)
          #print('\n')

          times_local_new.append(FCIs[i].times[j])
          time_schedule_local_new.append(best)

        else:
          packets_originally_sent = FCIs[i].timeschedule[j]
          packets_to_send = packets_originally_sent
          packets_to_send.append(packet_lost)
          times_local_new.append(FCIs[i].times[j])
          time_schedule_local_new.append(packets_to_send)
      # if critical packet was not lost in previous time moment
      else:
        # just copy original timeschedule into a new one for this time moment
        times_local_new.append(FCIs[i].times[j])
        time_schedule_local_new.append(FCIs[i].timeschedule[j])

      # if critical packet is lost in this time moment
      if FCIs[i].times[j] in times_to_lose[i]:
        #print('this time moment ' + str(FCIs[i].times[j]) + ' is a lost packet time, and it is a time ' + str(FCIs[i].times[j]) + ' in a list of lost packets times of this FCI ' + str(times_to_lose[i]))
        #print('\n')
        lost = True
      # if critical packet is not lost in this time moment
      else:
        #print('this time moment ' + str(FCIs[i].times[j]) + ' is not a lost packet time')
        #print('\n')
        lost = False

      #print('\n\n\n')

    # calculate number and sum of sizes of new packets
    for j in range(0, len(time_schedule_local_new)):
      num_of_new_packets += len(time_schedule_local_new[j])
      for packet in time_schedule_local_new[j]:
        sum_of_sizes_of_new_packets += packet.size

    # ASSIGN A NEW PACKAGE SENDING SCHEDULE TO THE FCI
    FCIs[i].schedule(times_local_new, time_schedule_local_new)

    times_global_new.append(times_local_new)
    time_schedule_global_new.append(time_schedule_local_new)

  '''
  print('num_of_original_packets: ', num_of_original_packets)
  print('sum_of_sizes_of_original_packets: ', sum_of_sizes_of_original_packets)
  print('num_of_new_packets: ', num_of_new_packets)
  print('sum_of_sizes_of_new_packets: ', sum_of_sizes_of_new_packets)
  print('\n')

  print('sum_of_cfuns_new: ', sum_of_cfuns_new)
  print('\n')

  print("Reading timeschedule global variables:")
  '''
  num_of_new_packets = 0
  sum_of_sizes_of_new_packets = 0
  for i in range(0, len(time_schedule_global_new)):
    for j in range(0, len(time_schedule_global_new[i])):
        num_of_new_packets += len(time_schedule_global_new[i][j])
        for packet in time_schedule_global_new[i][j]:
          sum_of_sizes_of_new_packets += packet.size
  '''        
  print('num_of_new_packets: ', num_of_new_packets)
  print('sum_of_sizes_of_new_packets: ', sum_of_sizes_of_new_packets)
  print('\n')
  '''

  return times_global_new, time_schedule_global_new






# defines the behaviour of GUI button for running the proposed approach with data losses
# sets occupancy of every segment to zero and runs the proposed algorithm with data losses
def ButtonOptimalWithLoss():

  # first part same as in optimal without losses
  global signals, controllers, tasks, datasets, switches, fcis, segments
  signals, controllers, tasks, datasets, switches, fcis, segments = loadFromExcel()
  #for i in range(0,len(segments)):
  #  segments[i].occ=0
  # call the optimal before losses
  times, time_schedule = Optimal(fcis)

  #calculateSegmentsOccupancy(fcis)
  #exportResultsToExcel(fcis, segments)

  # get the loss rate
  lossRate = float(eLossRate.get()) / 100
  print('lossRate: ', lossRate)
  print('\n')

  # times in which pakcets are lost
  times_to_lose = []
  # classes' objects to lose
  packets_to_lose = []
  # indices with respect to the order of the packets in the FCI
  packets_to_lose_indices = []

  # loop that goes through the FCIs
  # in current implementation every FCI losses the same percentage of packets as defined with lossRate
  for i in range(0, len(fcis)):

    # find original numbers of packets in the current FCI
    original_num_of_packets = 0
    for j in range(0, len(fcis[i].timeschedule)):
      original_num_of_packets += len(fcis[i].timeschedule[j])
    #print('fcis[' + str(i) + '].original_num_of_packets: ', original_num_of_packets)

    # calculate number of packets to lose from this FCI
    num_of_packets_to_lose = int(lossRate * original_num_of_packets)
    #print('fcis[' + str(i) + '].num_of_packets_to_lose: ', num_of_packets_to_lose)

    # numbers of packets that will be sent (not lost)
    new_num_of_packets = original_num_of_packets - num_of_packets_to_lose
    #print('fcis[' + str(i) + '].new_num_of_packets: ', new_num_of_packets)

    # choose which packets to lose in the current FCI by packet ID/index (in the FCI) starting from 0
    packets_to_lose_indices_local = []
    for j in range(0, num_of_packets_to_lose):
      # n - packet ID in the FCI
      n = random.randint(0, original_num_of_packets - 1)
      # find packet ID that is not already added to packets_to_lose_local
      if n in packets_to_lose_indices_local:
        while n in packets_to_lose_indices_local:
          n = random.randint(0, original_num_of_packets - 1)
      packets_to_lose_indices_local.append(n)
    packets_to_lose_indices_local.sort()
    packets_to_lose_indices.append(packets_to_lose_indices_local)
    #print('fcis[' + str(i) + '].packets_to_lose_indices_local: ', packets_to_lose_indices_local)

    # find packets and times of packets to lose based on IDs of packets to lose in fcis' timeschedules
    ID = 0
    packets_temp = []
    times_temp = []
    for j in range(0, len(fcis[i].timeschedule)):
      for k in range(0, len(fcis[i].timeschedule[j])):
        if ID  in packets_to_lose_indices_local:
          packets_temp.append(fcis[i].timeschedule[j][k])
          times_temp.append(fcis[i].times[j])
        ID += 1
    packets_to_lose.append(packets_temp)
    times_to_lose.append(times_temp)

    # just printing current fci's times and timeschedule
    '''
    print('fcis[' + str(i) + '].times: ', fcis[i].times)
    for j in range(0, len(fcis[i].timeschedule)):
      print('fcis[' + str(i) + '].timeschedule.[' + str(j) + ']: ', fcis[i].timeschedule[j])
    '''

    #fcis[i].clearTimesAndTimeschedule()

    #print('\n')

  # print times, packets and packets' indices to lose
  '''
  print('times_to_lose: ', times_to_lose)
  print('\n')
  print('packets_to_lose: ', packets_to_lose)
  print('\n')
  print('packets_to_lose_indices: ', packets_to_lose_indices)
  print('\n')
  '''

  '''
  print('times_original: ', times_original)
  print('\n')
  print('time_schedule_original: ', time_schedule_original)
  print('\n')
  '''

  #'''
  #global signals, controllers, tasks, datasets, switches, fcis, segments
  #signals, controllers, tasks, datasets, switches, fcis, segments = loadFromExcel()
  #for i in range(0, len(segments)):
  #  segments[i].occ = 0
  times_new, time_schedule_new = OptimalWithLoss(fcis, times_to_lose, packets_to_lose, packets_to_lose_indices, times, time_schedule, datasets)
  #'''

  calculateSegmentsOccupancy(fcis)
  e1.delete(0, END)
  #Len = 10 - len(str(networkOccupancy(segments))) - 1
  Len = 10 - len(str(sum(segments_occupancies))) - 1
  spaces = str(' ') * Len
  #e1.insert(0, str(networkOccupancy(segments)) + spaces + 'B')
  e1.insert(0, str(sum(segments_occupancies)) + spaces + 'B')
  exportResultsToExcel(fcis, True)

  # print times, packets and packets' indices to lose
  #'''
  print('times_to_lose: ', times_to_lose)
  print('\n')
  #print('packets_to_lose: ', packets_to_lose)
  #print('\n')
  #print('packets_to_lose_indices: ', packets_to_lose_indices)
  #print('\n')
  #'''

  '''
  print('times_new: ', times_new)
  print('\n')
  print('time_schedule_new: ', time_schedule_new)
  print('\n')
  '''



# defines the behaviour of GUI button for running the proposed approach with data losses
# sets occupancy of every segment to zero and runs the proposed algorithm with data losses
def ButtonOptimalWithLossExp(network_model, allowed_misses, loss_rate, sample):
  # first part same as in optimal without losses
  signals, controllers, tasks, datasets, switches, fcis, segments = loadFromExcelExp(network_model, allowed_misses)
  #for i in range(0,len(segments)):
  #  segments[i].occ=0
  # call the optimal before losses
  times, time_schedule = OptimalExp(fcis, signals)

  # get the loss rate
  lossRate = loss_rate

  # times in which pakcets are lost
  times_to_lose = []
  # classes' objects to lose
  packets_to_lose = []
  # indices with respect to the order of the packets in the FCI
  packets_to_lose_indices = []

  # loop that goes through the FCIs
  # in current implementation every FCI losses the same percentage of packets as defined with lossRate
  for i in range(0, len(fcis)):

    # find original numbers of packets in the current FCI
    original_num_of_packets = 0
    for j in range(0, len(fcis[i].timeschedule)):
      original_num_of_packets += len(fcis[i].timeschedule[j])
    #print('fcis[' + str(i) + '].original_num_of_packets: ', original_num_of_packets)

    # calculate number of packets to lose from this FCI
    num_of_packets_to_lose = int(lossRate * original_num_of_packets)
    #print('fcis[' + str(i) + '].num_of_packets_to_lose: ', num_of_packets_to_lose)

    # numbers of packets that will be sent (not lost)
    new_num_of_packets = original_num_of_packets - num_of_packets_to_lose
    #print('fcis[' + str(i) + '].new_num_of_packets: ', new_num_of_packets)

    # choose which packets to lose in the current FCI by packet ID/index (in the FCI) starting from 0
    packets_to_lose_indices_local = []
    for j in range(0, num_of_packets_to_lose):
      # n - packet ID in the FCI
      n = random.randint(0, original_num_of_packets - 1)
      # find packet ID that is not already added to packets_to_lose_local
      if n in packets_to_lose_indices_local:
        while n in packets_to_lose_indices_local:
          n = random.randint(0, original_num_of_packets - 1)
      packets_to_lose_indices_local.append(n)
    packets_to_lose_indices_local.sort()
    packets_to_lose_indices.append(packets_to_lose_indices_local)
    #print('fcis[' + str(i) + '].packets_to_lose_indices_local: ', packets_to_lose_indices_local)

    # find packets and times of packets to lose based on IDs of packets to lose in fcis' timeschedules
    ID = 0
    packets_temp = []
    times_temp = []
    for j in range(0, len(fcis[i].timeschedule)):
      for k in range(0, len(fcis[i].timeschedule[j])):
        if ID  in packets_to_lose_indices_local:
          packets_temp.append(fcis[i].timeschedule[j][k])
          times_temp.append(fcis[i].times[j])
        ID += 1
    packets_to_lose.append(packets_temp)
    times_to_lose.append(times_temp)

  
  
  global segments_occupancies, occToSbtrct

  RESEND = 0
  times_new, time_schedule_new = OptimalWithLossExp(fcis, times_to_lose, packets_to_lose, packets_to_lose_indices, times, time_schedule, datasets, signals, segments, switches, controllers)

  segments_occupancies = [0.0] * 13
  occToSbtrct = [0] * 13

  calculateSegmentsOccupancyExp(fcis, segments)
  exportResultsToExcelExpLoss(fcis, allowed_misses, loss_rate, RESEND, sample)



  RESEND = 1

  segments_occupancies = [0.0] * 13
  occToSbtrct = [0] * 13

  signals, controllers, tasks, datasets, switches, fcis, segments = loadFromExcelExp(network_model, allowed_misses)
  #for i in range(0,len(segments)):
  #  segments[i].occ=0
  # call the optimal before losses
  times, time_schedule = OptimalExp(fcis, signals)

  times_new, time_schedule_new = OptimalWithLossExp(fcis, times_to_lose, packets_to_lose, packets_to_lose_indices, times, time_schedule, datasets, signals, segments, switches, controllers)

  calculateSegmentsOccupancyExp(fcis, segments)
  exportResultsToExcelExpLoss(fcis, allowed_misses, loss_rate, RESEND, sample)










# code for running the algorithm without the GUI
# MAIN

#signals, controllers, tasks, datasets, switches, fcis, segments = loadFromExcel()

#Ref(fcis)
#Optimal(fcis)
#calculateSegmentsOccupancy(fcis)
#occupancy=networkOccupancy(segments)
#exportResultsToExcel(fcis, segments)
# end of the code for running the algorithm without the GUI

#signals, controllers, tasks, datasets, switches, fcis, segments = loadFromExcel()
'''
for i in range(0, len(datasets)):
  print('i = ', i)
  print('FCI.ID = ', datasets[i].FCI.ID)
  for s in datasets[i].path:
    print(s.ID)
  #print('Controller-Switch.ID = ', datasets[i].controller.switch)
  print('Controller.ID = ', datasets[i].controller.ID)  
  print('\n')  
'''

#'''
# GUI architecture
root = Tk()

root.title("ECBS project")

e = Entry(root, width = 10, fg='black', bg='white', borderwidth = 2)
e.grid(row=0,column=1)

e1 = Entry(root, width = 10, fg='black', bg='white', borderwidth = 2)
e1.grid(row=1,column=1)

labelOcc = Label(root, text='Total network occupancy:')
labelOcc.grid(row=1,column=0)

labelOT = Label(root, text='Execution time (ms):')
labelOT.grid(row=0,column=0)

buttonAlgRef = Button(root, text='Run reference case', height=3, width=25, command=ButtonRef, fg='black', bg='white')
buttonAlgRef.grid(row=2,column=0)

buttonAlgOpt = Button(root, text='Run optimal solution', height=3, width=25, command=ButtonOptimal, fg='black', bg='white')
buttonAlgOpt.grid(row=2,column=1)

buttonOcc = Button(root, text='Calculate network occupancy', height=3, width=25, command=ButtonOcc, fg='black', bg='white')
buttonOcc.grid(row=3,column=0)

buttonExport = Button(root, text='Export to excel', height=3, width=25, command=lambda: exportResultsToExcel(fcis), fg='black', bg='white')
buttonExport.grid(row=3,column=1)


eLossRate = Entry(root, width = 10, fg='black', bg='white', borderwidth = 2)
eLossRate.grid(row=4,column=1)

# loss rate label
labelLossRate = Label(root, text='Enter loss rate (%):')
labelLossRate.grid(row=4,column=0)

# optimal with loss button
buttonAlgOptWithLoss = Button(root, text='Run optimal solution with data losses', height=3, width=55, command=ButtonOptimalWithLoss, fg='black', bg='white')
buttonAlgOptWithLoss.grid(row=6, column=0, columnspan=4, sticky=W, pady=2)

# optimal with loss button
buttonAlgOptWithLoss = Button(root, text='Run reference case with data losses', height=3, width=55, command=ButtonOptimalWithLoss, fg='black', bg='white')
buttonAlgOptWithLoss.grid(row=5, column=0, columnspan=4, sticky=W, pady=2)

root.mainloop()
#'''










