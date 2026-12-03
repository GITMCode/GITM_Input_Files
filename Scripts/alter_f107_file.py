#!/usr/bin/env python

import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from datetime import datetime
from pyitm.fileio import f107io
from pyitm.general import smooth
from pyitm.plotting import line_plots, axes

import numpy as np

f107file = '/Users/ridley/Software/GITM/srcData/f107.txt'
f107output = './f107_altered.txt'

goalDate = datetime(2024, 8, 8)

# 1/100
#goalF107Value = 405.0
#goalF107AValue = 281.0

# 1/300
#goalF107Value = 428.0
#goalF107AValue = 311.0

# 1/1000
goalF107Value = 444.0
goalF107AValue = 337.0

nDaysHalf = 6

# this is defining the half window of the data to include.
# if we modeled one day, we would need half window of 81/2 + 1 days
# let's just roughly double it:
halfWindow = 2.0 * 81.0 * 86400.0 / 2.0

f107Original = f107io.read_f107_file(f107file)

f107Altered = {'f107': [],
               'f107a': [],
               'times': []}

for iT, time in enumerate(f107Original['times']):
    dt = np.abs((time - goalDate).total_seconds())
    if (dt < 12.0 * 3600.0):
        F107 = f107Original['f107'][iT]
        F107A = f107Original['f107a'][iT]
        iTime_ = iT

aveDiff = goalF107AValue - F107A
valueDiff = goalF107Value - F107
print('Originals and Diffs : ', F107, F107A, valueDiff, aveDiff)
# alter aveDiff by valueDiff * 2, to account for the 2 days before/after:
#aveDiff = aveDiff - valueDiff / 81.0 * 1.0# (1 + nDaysHalf/2)

iTime_ = 0
counter = 0
for iT, time in enumerate(f107Original['times']):
    dt = np.abs((time - goalDate).total_seconds())
    if (dt < halfWindow):
        f107Altered['times'].append(time)
        fo = f107Original['f107'][iT] + aveDiff
        fa = f107Original['f107a'][iT] + aveDiff
        if (dt <= nDaysHalf * 86400.0):
            weight = 1.0 * (nDaysHalf * 86400.0 - dt) / (nDaysHalf * 86400.0)
            print('Adding : ',  weight * (valueDiff - aveDiff))
            fo = fo + weight * (valueDiff - aveDiff)
            if (dt < 12.0 * 3600.0):
                iTime_ = counter
        f107Altered['f107'].append(fo)
        f107Altered['f107a'].append(fa)
        counter = counter + 1

half = 81.0 * 86400.0 / 2.0
smoothed = smooth.smooth_1d(f107Altered['times'], f107Altered['f107'], half)
aveDiff = goalF107AValue - smoothed[iTime_]
print('After altering and smoothing, 81 day average : ', \
          smoothed[iTime_], ' ; goal : ', goalF107AValue)
print('  need to adjust by : ', aveDiff)

message = 'Output from alter_f107_file.py'
f107io.write_f107_file(f107Altered, message = message, fileout = f107output)

xSize = 7.5
ySize = 10.0
dpi = 150
fig = plt.figure(figsize=(xSize, ySize), dpi = dpi)

yBot = 0.11
yTop = 0.05
yBuf = 0.05
ax = axes.get_axes_one_column(fig,
                              2,
                              yBot,
                              yTop,
                              yBuf, xLeft = 0.15)

ax[0].plot(f107Original['times'], f107Original['f107'], linewidth = 3.0, color = 'k', alpha = 0.3, label = 'Original')
ax[0].plot(f107Altered['times'], f107Altered['f107'], linewidth = 3.0, color = 'b', alpha = 1.0, label = 'Altered')
ax[0].set_xlim(f107Altered['times'][0], f107Altered['times'][-1])
ax[0].legend()
ax[0].set_ylabel('F107 Values')

ax[1].plot(f107Original['times'], f107Original['f107a'], linewidth = 3.0, color = 'k', alpha = 0.3, label = 'Original')
ax[1].plot(f107Altered['times'], f107Altered['f107a'], linewidth = 3.0, color = 'b', alpha = 1.0, label = 'Altered')
ax[1].set_xlim(f107Altered['times'][0], f107Altered['times'][-1])
ax[1].legend()
ax[1].set_ylabel('F107A Values')

outFile = 'f107_altered.png'
print(" ==> Writing file : ", outFile)
fig.savefig(outFile)
plt.close(fig)
