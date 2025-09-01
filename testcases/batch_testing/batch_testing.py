#!/usr/bin/python3


import argparse,sys
from scripts.generate_experiment_conf import gen_exp_conf,gen_exp_select_conf
from scripts.generate_benchmark_config import gen_bench_conf
from scripts.run_experiments import run_exp
from scripts.eval_results import collect_results
from scripts.run_single import run_single
from scripts.parse_loop_anno import parse_loop_anno


def parse_base_args():
    """ Parse arguments """
    parser = argparse.ArgumentParser(prog="Batch Tester",description="This program can be used to test llvmta on a set of benchmarks with a set of configurations")
    option_help_text="""run: runs the tests call batch_testing run --help for additional help
                        \ngenerate or gen : tool to generate config files call batch_testing gen --help for additional help"""
    parser.add_argument("command", help=option_help_text,choices=['run','run_single','gen','generate','loop','parse_loop_anno'])
    args = parser.parse_args(sys.argv[1:2])
    return args

def parse_run_args():
    parser = argparse.ArgumentParser(prog="Batch Tester Run",description="This program can be used to test llvmta on a set of benchmarks with a set of configurations")
    parser.add_argument("-s","--system_config",required=True,help="system config json file",metavar="system_config.json")
    parser.add_argument("-b",'--bench_select_conf',required=True,help='Config selecting the benchmarks to be analyzed',metavar='bench_select_conf.json')
    parser.add_argument("-e",'--exp_select_conf',required=True,help='Experiment selection config file',metavar='exp_select_conf.json')
    parser.add_argument('-m','--multithreading',default=False,action='store_true',help='Activates multithreading')
    parser.add_argument('-f',"--folder",required=True,metavar='PATH',help="Folder where results are moved to")
    args = parser.parse_args(sys.argv[2:])
    return args

def parse_run_single_args():
    parser = argparse.ArgumentParser(prog="Batch Tester Run Single Benchmark",description="This program can be used to test llvmta on a set of benchmarks with a set of configurations")
    parser.add_argument("-b",'--benchmark',required=True,help='Directory of the benchmark')
    parser.add_argument("-e",'--exp_conf',required=True,help='Experiment config file',metavar='exp_conf.json')
    parser.add_argument("-i",'--include',help='Paths to additional .c files (<path>,<path>,...)')
    args = parser.parse_args(sys.argv[2:])
    return args

def parse_loop_anno_args():
    parser = argparse.ArgumentParser(prog="Batch Tester Parse Loop Annotations",description="This program can be used to parse loop annotations from a benchmarks to the loop annotation files required by llvmta")
    parser.add_argument("-b",'--bench_select_conf',required=True,help='Directory of the benchmarkConfig selecting the benchmarks to be analyzed')
    parser.add_argument("-f",'--force',help='forces the override of existing loop annotation files',action='store_true',default=False)
    args = parser.parse_args(sys.argv[2:])
    return args

def parse_gen_args():
    parser = argparse.ArgumentParser(prog="Batch Tester Generate",description="This program can be used to test llvmta on a set of benchmarks with a set of configurations")
    parser.add_argument("-t","--type",required=True,help="Type of config file that should be generated (experiment config, experiment selection config, benchmark selection config)",choices=['exp_conf','exp_select_conf','bench_select_conf'])
    parser.add_argument("-f","--file",required=True,help="The config file to be generated",metavar="config_file.json")
    parser.add_argument("--folder",metavar='PATH',help="When generating a selection config this specifies the path under which benchmarks or experiment configs can be found")
    parser.add_argument("--default",default="llvmta",choices=['llvmta','rtas'],help="Selects the source for the initial values in the config")
    parser.add_argument("--debug", default=False,action='store_true',help="When generating a selection config all items will be deactivated to make writing a config for debugging easier")
    args = parser.parse_args(sys.argv[2:])
    return args

if __name__ == "__main__":
    base_args = parse_base_args()
    if (base_args.command=='run'):
        run_args = parse_run_args()
        run_exp(run_args.system_config,run_args.exp_select_conf,run_args.bench_select_conf,run_args.multithreading,run_args.folder)
        collect_results(run_args.exp_select_conf,run_args.bench_select_conf,run_args.folder)

    if (base_args.command=='run_single'):
        run_args = parse_run_single_args()
        c_files=[]
        if(run_args.include):
            c_files.extend(run_args.include.split(','))
        run_single(run_args.exp_conf,run_args.benchmark,set(c_files))


    if(base_args.command in ['gen','generate']):
        gen_args = parse_gen_args()
        if(gen_args.type=='exp_conf'):
            gen_exp_conf(gen_args.file,gen_args.default)
        if(gen_args.type=='exp_select_conf'):
            if(not gen_args.folder):
                print("the option --folder is required to select a set of experiment configs that should be added to selection config")
                exit(1)
            gen_exp_select_conf(gen_args.file,gen_args.folder)
        if(gen_args.type=='bench_select_conf'):
            if(not gen_args.folder):
                print("the option --folder is required to select a set of benchmarks that should be added to selection config")
                exit(1)
            gen_bench_conf(gen_args.file,gen_args.folder,gen_args.debug)

    if(base_args.command in ['loop','parse_loop_anno']):
        loop_args = parse_loop_anno_args()
        parse_loop_anno(loop_args.bench_select_conf,loop_args.force)



