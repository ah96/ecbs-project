# ECBS project

The code models a network in which FCIs send periodic signals to controllers through switches.
Signals travel in packages of limited size, and every package occupies the segments on its way.
The occupancy of a segment is the size in bytes of all packages sent over it within a given execution time. The network occupancy is the sum over all segments.

The repository studies how the network occupancy changes when packages are lost.
It holds the packing algorithms, the loss model and the scripts of the loss experiment: 30 random samples for every loss rate from 1 % to 10 %, their average and standard deviation, and three figures.

## Quick start

Python 3.8 to 3.11 with `tkinter` is needed. The reason is given in `requirements.txt`: the code needs pandas below 2.0.

```bash
pip install -r requirements.txt
cd data
PYTHONPATH=../src python ../experiments/run_experiments_losses.py
```

Every command is started from `data/` for a reason: the code addresses the workbooks by relative paths, which Python resolves against the working directory. This holds for `import main` as well, because `src/Preprocessing.py` reads the workbook when it is imported. Output files are written to the same folder.
`PYTHONPATH=../src` is needed because the experiment scripts import `main` from `src/`.

## Main commands

All commands are started from `data/`.

| Step | Command | Reads | Writes |
|---|---|---|---|
| 1 | `PYTHONPATH=../src python ../experiments/run_experiments_losses.py` | `Network.xlsx` | 300 workbooks `Results_allowed_misses_<am>_resend_<rs>_loss_<1 to 10>_sample_<0 to 29>.xlsx` |
| 2 | `python ../experiments/average_losses.py` | the 1200 workbooks of the four settings | four workbooks `Average_allowed_misses_<0 or 1>_resend_<0 or 1>.xlsx` |
| 3 | `python ../experiments/images.py` | the four `Average` workbooks | `model1_net_occ.png`, `model1_diff.png`, `model1_diff_rel.png` |

Step 1 is run four times, once for every combination of allowed misses (0 or 1) and resend (0 or 1). The section "Settings" says what to change between the runs.

- A `Results` workbook has one sheet per FCI and the sheet `Network occupancy`. A row of an FCI sheet gives a sending time, the number of packets sent at that time and, for every packet, its size and the IDs of its signals. The last sheet gives the occupancy of the 13 segments and the total.
- An `Average` workbook has one sheet per loss rate, `loss1` to `loss10`, with the average and the sample standard deviation of these 14 values over the 30 samples.
- The figures use the setting without allowed misses. They show the total network occupancy over the loss rate for resend 0 (labelled "Proposed solution") and resend 1 (labelled "Reference case"), the absolute difference of the two, and the difference relative to resend 1.

## Layout

```
src/
  main.py                    packing algorithms, cost function, loss model, occupancy, export
  Preprocessing.py           reads the workbook, defines the segments, finds the paths
  classes.py                 data model and helper functions for periods
experiments/
  run_experiments_losses.py  step 1: the samples of the loss experiment
  average_losses.py          step 2: average and standard deviation per loss rate
  images.py                  step 3: the figures
  run_experiments_models.py  comparison of the network models (does not start, see "Status")
data/
  Network.xlsx               topology 1 (active in the code)
  Network2.xlsx              topology 2
  Network3.xlsx              topology 3
  Network_models.xlsx        network models 2 to 4
requirements.txt             Python packages, each with its reason
```

## Model

| Term | Meaning in the code |
|---|---|
| Signal | A value with a size in bytes and a number of allowed misses. |
| Dataset | The signals of one task of a controller. They are sent together, once per signals reading period. |
| FCI | The node that sends the datasets of its signals. The abbreviation is used as in the workbooks. |
| Segment | The link between two nodes: switch to switch, switch to controller, or controller to controller. |
| Path | The segments from the switch of an FCI to the controller of a dataset. |
| Package | Carries signals. Its size is 33 B plus the sizes of its signals, and at most 1500 B (`MAX_PACKAGE_SIZE`). The export files use the word "packet". |
| Cost | The sum, over a set of packages, of the package size multiplied by the number of distinct segments on the paths of the package. |

The schedule of an FCI repeats with its hyperperiod, the least common multiple of the periods of its datasets.

Two ways of building the packages are implemented in `src/main.py`:

- **Reference case** (`Ref`). At every sending time each dataset is packed on its own with the Next-Fit algorithm.
- **Proposed approach** (`Optimal`). At every sending time the datasets that are due are grouped in several ways. Each grouping is packed with the Best-Fit Decreasing algorithm, signals that may still be missed are left out, and the grouping with the lowest cost is kept.

Each topology workbook describes 2400 signals, 80 tasks, 24 FCIs, 10 controllers and 4 switches. The 13 segments of a topology are listed in `load_segments` in `src/Preprocessing.py`.
A network model is an assignment of the 80 tasks to the controllers. Model 1 is the sheet `Controllers` of the topology workbook, and models 2 to 4 are the sheets `Model_2` to `Model_4` of `Network_models.xlsx`.

## Loss experiment

One sample is computed by `ButtonOptimalWithLossExp` in `src/main.py`:

1. The workbook is read and the schedule of the proposed approach is built.
2. For every FCI, the loss rate times the number of its packages, rounded down, gives the number of lost packages. They are selected at random.
3. `OptimalWithLoss` builds the schedule with losses. A lost package is dropped at a switch selected at random on its path, and its size is subtracted from the occupancy of the segments of the path after that switch. At the next sending time of the FCI the signals of the lost package are sent again, in the way that `RESEND` selects.
4. `calculateSegmentsOccupancyExp` computes the occupancy of every segment for an execution time of 9000 ms.

## Settings

The settings are constants in the code. There is no command-line option.

| Setting | File | Value | Meaning |
|---|---|---|---|
| `ALLOWED_MISSES` | `src/Preprocessing.py` | 0 | 1: the allowed misses of a signal are read from the column `Allowed repetitions`. 0: no signal may be missed. |
| `RESEND` | `src/main.py` | 0 | 0: the signals of a lost package are packed again together with the datasets that are due, and the grouping with the lowest cost is kept. Other values: the lost package is sent again unchanged. |
| `NETWORK_MODEL` | `src/Preprocessing.py` | 1 | The network model, 1 to 4. |
| `am`, `rs` | `experiments/run_experiments_losses.py` | 1, 1 | The values of allowed misses and resend that are written into the names of the output files. |
| `sample_size` | `experiments/run_experiments_losses.py`, `experiments/average_losses.py` | 30 | The number of samples per loss rate. |

`am` and `rs` only name the files. They do not set `ALLOWED_MISSES` and `RESEND`, so the three places have to be changed together before a run. In the repository they disagree: the settings are 0 and 0, the names say 1 and 1.

The topology is selected by editing `src/Preprocessing.py` in two places that have to describe the same network: the workbook name in the five `load_` functions that read a sheet, and the segment block in `load_segments`.

## Status

- No result files and no figures are part of the repository. The value at loss rate 0 in the figures is typed into `experiments/images.py` (list `am_0`).
- `experiments/run_experiments_models.py` does not start. It uses `OptimalExp`, `exportResultsToExcelExp` and `loadFromExcelExp`, which were removed from the code in the commit `fbe99ce` ("experiments done").
- The window of `src/main.py` is commented out. The functions `ButtonOcc`, `ButtonOptimalWithLoss` and `calculateSegmentsOccupancy` still use its entry fields and cannot be called without it.
- The exports call `ExcelWriter.save()`, which pandas removed in version 2.0. With a newer pandas, step 1 stops when it writes the first workbook.
- The random selection of lost packages has no seed, so two runs give different samples.
- `experiments/average_losses.py` contains the numbers 30 and 29 a second time, in the loop of the standard deviation. They have to follow a change of `sample_size`.
- There are no tests.

## Related repository

The first commit of this repository holds the code and the three topology workbooks of [Multi-constrained Network Occupancy Optimization](https://github.com/ah96/Multi-constrained_Network_Occupancy_Optimization). The data losses, the network models and the experiment scripts were added here.
