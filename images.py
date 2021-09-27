import pandas as pd
import matplotlib.pyplot as plt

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

losses = [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
am_0 = [988965, 1264839, 723399, 3130377, 4465401, 320247, 725145, 2266524, 1342896, 2364696, 857331, 1054581, 490680, 19995081]    
am_1 = [315924, 425202, 211725, 1003725, 1421127, 89190, 220848, 769824, 495135, 736698, 279528, 303513, 185028, 6457467]

# abs change of network occ with loss without allowed misses
y_am_0_rs_0 = [am_0[-1] / 1000]
y_am_0_rs_1 = [am_0[-1] / 1000]
for i in range(0, 10):
    y_am_0_rs_0.append(am_0_rs_0_avg[i][-1] / 1000)
    y_am_0_rs_1.append(am_0_rs_1_avg[i][-1] / 1000)
print(y_am_0_rs_0)
print(y_am_0_rs_1)
plt.plot(losses, y_am_0_rs_0, 'r')
plt.plot(losses, y_am_0_rs_1, 'g')
plt.savefig("nett_occ_am_0")
plt.clf()

# abs change of network occ with loss without allowed misses
y_am_1_rs_0 = [am_1[-1] / 1000]
y_am_1_rs_1 = [am_1[-1] / 1000]
for i in range(0, 10):
    y_am_1_rs_0.append(am_1_rs_0_avg[i][-1] / 1000)
    y_am_1_rs_1.append(am_1_rs_1_avg[i][-1] / 1000)
print(y_am_1_rs_0)
print(y_am_1_rs_1)
plt.plot(losses, y_am_1_rs_0, 'r')
plt.plot(losses, y_am_1_rs_1, 'g')
plt.savefig("nett_occ_am_1")
plt.clf()

'''
fig = plt.figure(frameon=False)
w = 6.4
h = 4.8
fig.set_size_inches(w, h)
ax = plt.Axes(fig, [0., 0., 1., 1.])
ax.set_axis_off()
fig.add_axes(ax)
ax.scatter(losses, y_am_0, c='black', marker='o')
fig.savefig("net_occ_am_0")
'''