#from classes import *
#from Preprocessing import *
from main import ButtonOptimalWithLossExp, find_max_list_len
import pandas as pd

am = 1
rs = 1

sample_size = 30


 # function that writes results to the Excel
def exportResults(fcis, allowed_misses, loss_rate, resend, sample, segments_occupancies):
  # create Results.xslx Excel file
  writer = pd.ExcelWriter(r'Results' + '_allowed_misses_' + str(allowed_misses) + '_resend_' + str(resend) + '_loss_' + str(int(loss_rate)) + '_sample_' + str(sample) + '.xlsx', engine='openpyxl')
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

for loss in range(1, 11):
    loss_rate = float(loss) / 100
    for sample in range(0, sample_size):
        print('loss: ', loss_rate)
        print('sample: ', sample)
        fcis, segments_occupancies = ButtonOptimalWithLossExp(loss)
        exportResults(fcis, am, loss, rs, sample, segments_occupancies)


