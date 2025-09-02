# Batch Testing Tool for LLVMTA
The LLVMTA tool gets the processor specifics like cache size or replacement policies and the specifics on the analysis that should be run from a large number of command line arguments.
It also requires a program, that is compiled to llvm compiled and linked, and a corresponding loopbound file.
When analyzing and comparing different analysis on a suit of benchmarks manually specifying the commandline arguments quickly gets unfeasible even for a small number of analysis, cache configurations and benchmarks.

This Batch Testing tool automates this process.

All its files can be found in `llvmta/testcases/batch_testing`.

## Configuration
For a batch testing run it is necessary to configure which benchmarks, analysis and processor/cache configuration should be run and how they look like. In addition some specifics about the test system must be configured to prevent overloading the processor, memory or storage of the system.

This configuration is done using four different kinds of json files:

- **[System config file](./System%20config%20file.md):** This file is used to configure test system specific options. More details can be found [here](./System%20config%20file.md).
- **[Benchmark selection config file](./Benchmark%20selection%20config%20file.md):** This configuration file is used to specify which benchmarks should be run. More details can be found [here](./Benchmark%20selection%20config%20file.md). 
- **[Experiment config files](./Experiment%20config%20files.md):** These json files specify analysis and processor/cache configurations. One experiment config file specifies all benchmark independent llvmta commandline arguments needed to run one analysis and processor/cache configuration one multiple benchmarks. More details can be found [here](./Experiment%20config%20files.md).
- **[Experiment select config file](./Benchmark%20selection%20config%20file.md):** This file specifies the experiment configurations that should be tested. It consists of a list of Experiment config files and a bool value that enables them. More details can be found [here](./Benchmark%20selection%20config%20file.md)

## Running
The batch testing tool should be run **inside the llvmta docker container** and with a working directory `/workspaces/llvmta/testcases/batch_testing/`

The `./batch_testing.py run` program takes the following arguments:
- `-h, --help`: show a help message and exit
- `-s <system config file>, --system_config <system config file>` _required:_ specifies the system config file
-  `-b <benchmark selection config file>, --bench_select_conf <benchmark selection config file>`_required:_ specifies the benchmark selection config file
- `-e <experiment select config file>, --exp_select_conf <experiment select config file>`_required:_ specifies the experiment selection config file
- `-f PATH, --folder PATH`_required:_ specifies the folder where results are stored
- `-m, --multithreading`  Activates the execution of more than one benchmark at a time

### Example:
The following command executes all tests on the llvmta default configuration:
```
 ./batch_testing.py run -s system_config.json -b benchmark_configs/bench_select_conf.json -e experiment_selection_configs/llvmta_default_only.json -f results/ -m
```

## Functionality and additional notes
This tool compiles all tests sequentially. Tests that finish compiling are pooled. For tests the program uses the logical cores 0 to the max number assigned in the [system config file](./System%20config%20file.md). If one of these cores is free a new testcase form the pool is pinned to that core and executed. After all tests are finished the results folder is reorganized and a sql database with all results is created in the results folder.

Please note that due to the pinning of experiments to cores 
modern Intel CPUs with performance and efficiency cores might introduce systematic errors, when evaluating runtime. 

## Generating Loop bound annotation files
LLVMTA can not read loop bound annotations in codefiles natively. Instead it requires loop bound annotation csv files. These files map loops in the machine code to loop bounds. The batch testing tool is able to generate them from inline loop bound annotations.
```
./batch_testing.py parse_loop_anno -b bench_select_conf.json [-f]
```
This command needs a [benchmark selection config file](./Benchmark%20selection%20config%20file.md) that selects the bechmarks for which new loop bound annotation files schould be generated. You can use the `-f` option to replace already existing loop bound files.
After you run the command the loop bound annotation files can be found next to the code files of the benchmark. From there the batch testing tool will automatically detect and use them when running the benchmark. Since the loop bound annotation files are dependent on the machine code, the tool will create multiple, to serve different ISA's and compile arguments.
You can disable unwanted configs in `batch_testing/parse_loop_anno_configs/select_conf.json`