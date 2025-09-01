[home](./Home.md)
# Experiment config files
These json files specify analysis and processor/cache configurations.
One experiment config file specifies all benchmark-independent llvmta commandline arguments, that are needed to run one analysis and processor/cache configuration on multiple benchmarks.
An experiment config file can be created by copying and modifying an existing one, or be auto-generated from the help page configuration of llvmta.

## Structure
The options are grouped into the same categories as in the llvmta help page.
with the exception of `General`.
### Groups
- **General:** Options in this group are not only needed for llvmta but also when compiling the benchmarks. They are not directly inserted into an llvmta command, instead they are used to select a hard coded set of llvm specific arguments for llvmta and the compiler, that ensure proper compiling and analyzing of the llvm program file.
- **LLVMTACat:** In this group options can be found that specify the kind of analysis used and they configure it. This includes if and what kind of persistence analysis is used as well as in case of our competitiveness based analysis selects the types of competitiveness (block/non-block,hit/miss).
- **ContextSensitivityCat:** These options configure how context sensitive llvmta works. Some of them can be overwritten by benchmark specific values found in special files in the benchmark folders.
- **HardwareDescrCat:** These options configure the processor(excl. cache) model used. This includes the memory topology and pipeline of the processor.
- **CacheConfigCat:** These options configure the analyzed cache. This includes replacement policy, cache line size, associativity and number of cache sets.
- **WritebackCat:** Options for Writeback Analysis
- **ArrayCat:** Options for Array-aware Cache Analysis
- **CoRunnerSensitiveCat:** Options for Multi-Core Corunner-sensitive Analysis

### Types
Inside the groups the options are divided by there type:
- **`options`:** A variable that is either assigned a value by the commandline option or defaults to a default value. If the value specified in the experiment configuration file matches the default, the tool will not add it into the llvmta command, to make it a bit more readable.
- **`bits`:** These options can take multiple predefined values. An example would be the `CompetitivenessTypes` option: `ta-comp-types=block_miss,hit`.
There default value is always `not defined` and its behavior is described in the description of the option.
- **`lists`:** Typically lists of files. There are currently no benchmark independent list options in llvmta.

## Keys of an entry
- **`type`:** The c-type of the variable set by the option. (not available for `bits`)
- **`cl_name:`** The name used in the commandline.
- **`description`** A short description for the reader, taken from the help page
- **`value`** The string used as a value for the commandline. A commandline arg is always build by concatenating `cl_name+"="+value`.
- **`default`:** The default value for this option (not available for `bits` and `lists`)
- **possible_values:** If the c-type of the option is an enum, this key lists all available values with a short description. This key is not required and only there to inform a human reader.

## Defaults and Generation
Two defaults are provided in `llvmta/testcases/batch_testing/experiment_configs/defaults/`:
- `llvmta_default.json`: This config corresponds to running llvmta specifying only required fields.
- `rtas_default.json`: This config is the basis for the configs used in our rtas paper.

The batch testing tool can create these two defaults from the llvmta help page. This is only necessary if the options llvmta offers change.
See `./batch_testing.py gen -h` for more details on how to do this generation.

# RTAS experiment configs
For our rtas paper we used the `rtas_default.json` config and changed the following options: 
- InstrCachePersType
- DataCachePersType
- CompetitivenessTypes
- DataCacheReplPolType
- InstrCacheReplPolType
- Iassoc
- Dassoc
- Insets
- Dnsets

All experiment configs we used can be found in `llvmta/testcases/batch_testing/experiment_configs/rtas2025_test`

The naming we used follows: `<replacement policy>_<analysis>_k<associativity>_s<number of cache sets>.json`  



