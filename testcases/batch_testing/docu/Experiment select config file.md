[home](./Home.md)
# Experiment select config file
This file specifies the experiment configurations that should be tested. It consists of a list of Experiment config files and a boolean value that enables them.
## Syntax
```
{
    "<Path to experiment config>": <true/false>,
    "<Path to experiment config>": <true/false>,
    ...
    "<Path to experiment config>": <true/false>
}
```

**PATHS MUST BE ABSOLUTE OR RELATIVE TO `llvmta/testcases/batch_testing/.`**

## Example
An experiment config file enabling all configs we used in our rtas paper is provided here: `llvmta/testcases/batch_testing/experiment_selection_configs/rtas_tests.json`

A shorted view into this file for illustration:
```
{
    "experiment_configs/rtas2025_test/all_hit.json": true,
    "experiment_configs/rtas2025_test/all_miss.json": true,
    "experiment_configs/rtas2025_test/fifo_all_k1_s64.json": true,
    "experiment_configs/rtas2025_test/fifo_all_k2_s64.json": true,
    "experiment_configs/rtas2025_test/fifo_all_k4_s128.json": true,
    "experiment_configs/rtas2025_test/fifo_all_k4_s16.json": true,
    "experiment_configs/rtas2025_test/fifo_all_k4_s256.json": true,
    "experiment_configs/rtas2025_test/fifo_all_k4_s32.json": true,
    ...
    "experiment_configs/rtas2025_test/mru_miss_k8_s64.json": true
}
```
For more details on the naming of the specific configurations see [here](./Experiment%20config%20files.md#RTAS%20experiment%20configs)