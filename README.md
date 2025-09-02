# LLVMTA

This Repository contains LLVMTA a static timing analysis tool based on the LLVM compiler ecosystem.

## Setup with VS Code and Docker development container

1.) Get [VS CODE](https://code.visualstudio.com/) and necessary [extensions](https://code.visualstudio.com/docs/remote/remote-overview) for remote container development.

![alt text](dependencies/img/extension.gif)

2.a.) This repository supports VS code development containers. Just press F1 inside VS code and execute "Remote-Containers: Open Worksapce in Container..". Now continue with [building](#build-the-project)  the Project. Should you prefere to build the container yourself continue with the next steps.

![alt text](dependencies/img/open.gif)

2.b.) Build the Docker container from the Docker file. The default Dockerfile uses Ubuntu and Dockerfile.Arch uses Arch Linux.

```
docker build -t llvmtadocker:latest - < .devcontainer/Dockerfile
```
3.) Run the Docker dev container with Repository as Volume. The third line defines an extra Volume for the build folder and is optional.
```
docker run -i -d \
	-v {$path_to_this_repository}:/workspaces/llvmta:rw \
	-v {$path_to_build_bir}:/workspaces/llvmta/build:rw \
	--name $name_of_instance llvmtadocker:latest
```
4.) Now VS Code can be attached to the container.


## Build the project

If using VS code all config and build tasks can be triggered by shift+ctr+b.

1.) Config the project with the ./config.sh script. Be aware that llvm and LLVMTA requires a lot or RAM, should your System have only 16GB of RAM choose the "lowRes" configuration.
```
Script to configure llvm, clang and LLVMTA:
  dev | development          Configure for development.
  rel | release              Configure for Release.
  lowRes | lowResources      Configure for low Ram PC.
  distributed | dis          Configure for icecc distributed compiler.
  clean                      Removes build folder.
```
You will be asked to download llvm and clang at the first setup. The script will do so automatically.

![alt text](dependencies/img/config.gif)

3.) Build llvm, clang and LLVMTA with ninja. This is necessary at least once, so that the llvm and LLVMTA toolchain are of the same version.
```
cd build
ninja -j [#CPUs]
```
For later rebuilds it is enough to just build LLVMTA.
```
cd build
ninja -j [#CPUs] llvmta
```

![alt text](dependencies/img/build.gif)

## Using LLVMTA
This section showcases how to use LLVMTA on a simple test case of a nested loop example. Make sure LLVMTA is compiled.

1.) Change into the `testcases/batch_testing` folder.
```
cd testcases/batch_testing
```
2.) Run LLVMTA on the benchmark using the batch testing tool
```
./batch_testing.py run_single -b ../Benchmarks/loopexamples/nested/ -e experiment_configs/defaults/llvmta_default.json
```
All test cases are in the Benchmarks folder, please provide the path to the folder containing the .c file of the benchmark. Additional includes can be given with the -i option.
The `experiment_configs/defaults/llvmta_default.json` file specifies the options provided to LLVMTA (e.g. cache sizes).
For more details on the batch testing tool see `testcases/batch_testing/docu/Home.md` 

## Using Gurobi

To use Gurobi, simply place your gurobi.lic file in the dependencies folder.
The license will not be found, if its not named gurobi.lic! Otherwise LLVMTA will fallback to using LPsolve.
