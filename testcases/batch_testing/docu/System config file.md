[home](Home.md)
# System config file
This file is used to configure test system specific options.

## Configuration options
### max concurrent experiments
This option sets the limit of concurrently executed experiments.

Each experiment runs on not more then one logical core. We recommend a value a few logical cores less then the test system has.

To prevent the tool from filling up available memory or storage space we recommend:

- The test system should have ~20 GB storage space per parallel running experiment
- The test system should have ~4 GB RAM per parallel running experiment

### reduce output
If this option is set, the tool will delete all large artifacts llvmta produces directly after an experiment finishes. This is to reduce the over all needed storage space. Otherwise all artifacts of a run could end up filling 1 TB or more.

We recommend to only deactivate this for debugging single experiments.

## Example:
An example can be found here: `llvmta/testcases/batch_testing/system_config.json`.
We recommend modifying and using it in place.
Please note that the "description" and "recommendation" keys in that file are only to inform a user reading the file. They are not required.

Example:
```
{
    "max concurrent experiments":{
        "value": 10,
    }, 
    "reduce output":{
        "value": true,
    } 
}
```