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