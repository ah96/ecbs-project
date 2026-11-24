import pandas as pd
import re
import math

sample_size = 30

string = ['Average', 'Standard deviation']

for allowed_misses in range(0, 2):
    for resend in range(0, 2):
        writer = pd.ExcelWriter(r'Average' + '_allowed_misses_' + str(allowed_misses) + '_resend_' + str(resend) + '.xlsx', engine='openpyxl')
        
        for loss in range(1, 11):
            content = []
            values = []
            average = [0.0] * 14
            std_dev = [0.0] * 14
        
            for sample in range(0, sample_size):
                #name = 'Results' + '_allowed_misses_' + str(allowed_misses) + '_resend_' + str(resend) + '_loss_' + str(loss) + '_sample_' + str(sample) + '.xlsx'
                #print(name)
                excel = pd.read_excel(r'Results' + '_allowed_misses_' + str(allowed_misses) + '_resend_' + str(resend) + '_loss_' + str(loss) + '_sample_' + str(sample) + '.xlsx', sheet_name='Network occupancy', engine='openpyxl')

                sheet_name = pd.DataFrame(excel, columns=['Network occupancy per segments (B)'])


                print('allowed_misses:', allowed_misses)
                print('resend:', resend)
                print('loss:', loss)
                print('sample:', sample)
                print(sheet_name)
                print('\n')

                temp = sheet_name.values.tolist()

                #print(temp)

                values.append(temp)

                for i in range(0, 14):
                    average[i] += temp[i][0]
            
            for i in range(0, 14):
                average[i] /= sample_size
                for j in range(0, 30):
                    std_dev[i] += (values[j][i][0] - average[i]) ** 2
                std_dev[i] /= 29
                std_dev[i] = math.sqrt(std_dev[i])

            content.append(average)
            content.append(std_dev)                           
            df = pd.DataFrame(content)
            df = df.transpose()
            df.to_excel(writer, sheet_name='loss' + str(loss), index=False, header=string)
        
        writer.save()        