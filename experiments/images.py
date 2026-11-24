import pandas as pd
import matplotlib.pyplot as plt
from textwrap import wrap
import matplotlib.ticker as mtick

am_0_rs_0_avg = []
am_0_rs_0_std_dev = []

am_0_rs_1_avg = []
am_0_rs_1_std_dev = []

am_1_rs_0_avg = []
am_1_rs_0_std_dev = []

am_1_rs_1_avg = []
am_1_rs_1_std_dev = []

for loss in range(1, 11):
    am_0_rs_0 = pd.read_excel(r'Average' + '_allowed_misses_' + str(0) + '_resend_' + str(0) + '.xlsx', sheet_name='loss' + str(loss), engine='openpyxl')
    am_0_rs_0 = pd.DataFrame(am_0_rs_0, columns=['Average', 'Standard deviation'])
    am_0_rs_0 = am_0_rs_0.transpose()
    am_0_rs_0 = am_0_rs_0.values.tolist()
    #print('am_0_rs_0: ', am_0_rs_0)
    #print('\n')
    am_0_rs_0_avg.append(am_0_rs_0[0])
    am_0_rs_0_std_dev.append(am_0_rs_0[1])
    
    am_0_rs_1 = pd.read_excel(r'Average' + '_allowed_misses_' + str(0) + '_resend_' + str(1) + '.xlsx', sheet_name='loss' + str(loss), engine='openpyxl')
    am_0_rs_1 = pd.DataFrame(am_0_rs_1, columns=['Average', 'Standard deviation'])
    am_0_rs_1 = am_0_rs_1.transpose()
    am_0_rs_1 = am_0_rs_1.values.tolist()
    #print('am_0_rs_1: ', am_0_rs_1)
    #print('\n')
    am_0_rs_1_avg.append(am_0_rs_1[0])
    am_0_rs_1_std_dev.append(am_0_rs_1[1])
    
    am_1_rs_0 = pd.read_excel(r'Average' + '_allowed_misses_' + str(1) + '_resend_' + str(0) + '.xlsx', sheet_name='loss' + str(loss), engine='openpyxl')
    am_1_rs_0 = pd.DataFrame(am_1_rs_0, columns=['Average', 'Standard deviation'])
    am_1_rs_0 = am_1_rs_0.transpose()
    am_1_rs_0 = am_1_rs_0.values.tolist()
    #print('am_1_rs_0: ', am_1_rs_0)
    #print('\n')
    am_1_rs_0_avg.append(am_1_rs_0[0])
    am_1_rs_0_std_dev.append(am_1_rs_0[1])
    
    am_1_rs_1 = pd.read_excel(r'Average' + '_allowed_misses_' + str(1) + '_resend_' + str(1) + '.xlsx', sheet_name='loss' + str(loss), engine='openpyxl')
    am_1_rs_1 = pd.DataFrame(am_1_rs_1, columns=['Average', 'Standard deviation'])
    am_1_rs_1 = am_1_rs_1.transpose()
    am_1_rs_1 = am_1_rs_1.values.tolist()
    #print('am_1_rs_1: ', am_1_rs_1)
    #print('\n')
    am_1_rs_1_avg.append(am_1_rs_1[0])
    am_1_rs_1_std_dev.append(am_1_rs_1[1])

losses = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
am_0 = [988965, 1264839, 723399, 3130377, 4465401, 320247, 725145, 2266524, 1342896, 2364696, 857331, 1054581, 490680, 19995081]    
am_1 = [315924, 425202, 211725, 1003725, 1421127, 89190, 220848, 769824, 495135, 736698, 279528, 303513, 185028, 6457467]

# abs change of network occ with loss without allowed misses
y_am_0_rs_0 = [am_0[-1]]
y_am_0_rs_1 = [am_0[-1]]
for i in range(0, 10):
    y_am_0_rs_0.append(am_0_rs_0_avg[i][-1])
    y_am_0_rs_1.append(am_0_rs_1_avg[i][-1])

# abs change of network occ with loss without allowed misses
fig = plt.figure()
plt.subplots_adjust(wspace=0.6, hspace=0.6, left=0.12, bottom=0.12, right=0.96, top=0.92)
ax = fig.add_subplot(111)
line1, = ax.plot(losses, y_am_0_rs_0, 'go-')
line2, = ax.plot(losses, y_am_0_rs_1, 'ro-')
ax.legend([line1, line2], ['Proposed solution', 'Reference case'])
title = ax.set_title("\n".join(wrap("Network occupancy", 60)))
ax.set_xlabel('Loss percentage (%)')
ax.set_ylabel('Occupancy (B)')
ax.grid()
ax.set_xticks(losses)
#ax.set_yticks(difference)
#ax.yaxis.set_major_formatter(mtick.FormatStrFormatter('%.1e'))
plt.savefig("model1_net_occ")
plt.clf()


difference = []

zip_object = zip(y_am_0_rs_0 , y_am_0_rs_1)
for list1_i, list2_i in zip_object:
    difference.append(abs(list1_i-list2_i))

# abs change of network occ with loss without allowed misses
fig = plt.figure()
plt.subplots_adjust(wspace=0.6, hspace=0.6, left=0.17, bottom=0.12, right=0.96, top=0.9)
ax = fig.add_subplot(111)
ax.plot(losses, difference, 'bo-')
title = ax.set_title("\n".join(wrap("Absolute network occupancy difference between proposed solution and reference case", 60)))
ax.set_xlabel('Loss percentage (%)')
ax.set_ylabel('Occupancy (B)')
ax.grid()
ax.set_xticks(losses)
ax.set_yticks(difference)
#ax.yaxis.set_major_formatter(mtick.FormatStrFormatter('%.1e'))
plt.savefig("model1_diff")
plt.clf()


difference_relative = []

zip_object = zip(difference, y_am_0_rs_1)
for list1_i, list2_i in zip_object:
    difference_relative.append(100 * abs(list1_i/list2_i))

# abs change of network occ with loss without allowed misses
fig = plt.figure()
plt.subplots_adjust(wspace=0.6, hspace=0.6, left=0.17, bottom=0.12, right=0.96, top=0.9)
ax = fig.add_subplot(111)
ax.plot(losses, difference_relative, 'bo-')
title = ax.set_title("\n".join(wrap("Relative network occupancy difference between proposed solution and reference case", 60)))
ax.set_xlabel('Loss percentage (%)')
ax.set_ylabel('Relative occupancy difference decrease (%)')
ax.grid()
ax.set_xticks(losses)
ax.set_yticks(difference_relative)
#ax.yaxis.set_major_formatter(mtick.FormatStrFormatter('%.1e'))
plt.savefig("model1_diff_rel")
plt.clf()
print(difference_relative)
