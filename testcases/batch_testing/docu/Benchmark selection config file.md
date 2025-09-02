[home](./Home.md)

# Benchmark selection config file
This configuration file is used to specify which benchmarks should be run.

## Structure
This configuration file allows to group benchmarks recursively and allows to disable groups or individual benchmarks. Only benchmarks where all groups and it self is enabled are used for analysis. The first enable is a global enable. 

In the following example only bench1 and bench3 are used for analysis
```
{
    "enable": true,
    "group1": {
        "enable": true,
        "group2": {
            "enable": true,
            "bench1": {   
                "enable": true,
                "path": "...",
                "code_files": [...],
                "compile_args": ""
                },
            "bench2": {   
                "enable": false,
                "path": "...",
                "code_files": [...]
                }
        },
        "bench3": {   
                "enable": true,
                "path": "...",
                "code_files": [...],
                "compile_args": ""
                }
    },
    "group3": {
        "enable": false,
        "bench4": {   
                "enable": true,
                "path": "...",
                "code_files": [...]
                }
    }
```
## Fields of a benchmark entry
- **path** _required:_ Specifies the path to the folder where all its files are stored. In particular the external loopbound files for llvmta.
- **code_files** _required:_ List of paths to .c code files that should be compiled and linked.
- **compile_args** _optional:_ String of arguments that should be included into the compile command for this benchmark.

**ALL PATH MUST BE ABSOLUTE OR RELATIVE TO `llvmta/testcases/batch_testing/.`**


## Examples
An examples for all provided benchmarks can be found in 
`llvmta/testcases/batch_testing/benchmark_configs/bench_select_conf.json`


## Generation
```
./batch_testing.py gen -t bench_select_conf -f \
<name of new config file> --folder <folder with \
all benchmarks configs inside>
```
This command generates a benchmark selection config file for all benchmarks with in a folder and its subfolders.
Each benchmark must be in a separate subfolder.
The tool will replicate the folder structure in the recursive grouping of the benchmarks.

The generation is not perfect and some folder structures can cause problems. A manual check is advised. 
