import os,json,re,subprocess,sys,time

from scripts.run_experiments import run_exp

def run_single(exp_conf:str,bench_folder:str,c_files:set):

    # check for correct cwd
    sub_path="/testcases/batch_testing"
    if(os.getcwd()[-len(sub_path):]!=sub_path):
        print(f"This script can only be run from ${{main_folder}}{sub_path}/")
        exit(1)
        
    # setting up dummy config files

    subprocess.call('rm -fr ./tmp_single',shell=True)
    subprocess.call('mkdir ./tmp_single',shell=True)

    sys_conf='./tmp_single/tmp_sys_conf.json'
    sys_conf_f=open(sys_conf,'w')
    sys_conf_f.write('{"max concurrent experiments":{"value": 1},"reduce output":{"value": false}}')
    sys_conf_f.close()

    sel_conf='./tmp_single/tmp_select_conf.json'
    sel_conf_f=open(sel_conf,'w')
    sel_conf_f.write('{"'+exp_conf+'": true}')
    sel_conf_f.close()

    bench_name=os.path.split(os.path.dirname(bench_folder))[1]
    print('Setting up run of: '+bench_name)

    # scanning for benchmark files
    if(not os.path.isdir(bench_folder)):
        print(f"folder {bench_folder} not found")
        subprocess.call('rm -f ./tmp_single',shell=True)
        exit(1)

    for root,_,files in os.walk(bench_folder):
        for f in files:
            if(f[-2:]==".c"):
                c_files.add(root+f)
    
    print("Found the following .c files: ",end='')
    for f in c_files:
        print(f+", ",end='')
    print("You can use -i or --include to add more")

    # setting up dummy benchmark config files
    ben_conf='./tmp_single/tmp_bench_conf.json'
    ben_conf_f=open(ben_conf,'w')
    ben_conf_txt='{ "enable": true,"'+bench_name+'":{'
    ben_conf_txt+='"enable": true,'
    ben_conf_txt+='"path": "'+bench_folder+'",'
    ben_conf_txt+='"code_files": ['
    for f in c_files:
        ben_conf_txt+=f'"{f}",'
    ben_conf_txt=ben_conf_txt[:-1]
    ben_conf_txt+=']}}'
    ben_conf_f.write(ben_conf_txt)
    ben_conf_f.close()        


    # prepare results folder
    res_folder="./"+bench_name
    subprocess.call('rm -fr '+res_folder,shell=True)
    subprocess.call('mkdir '+res_folder,shell=True)

    #run
    run_exp(sys_conf,sel_conf,ben_conf,False,res_folder)

    # post process and clean up
    for root,d,_ in os.walk(res_folder):
        subprocess.call(f'mv {root+"/"+d[0]}/* {res_folder}',shell=True)
        subprocess.call(f'rm -fr {root+"/"+d[0]}',shell=True)
    subprocess.call('rm -fr ./tmp_single',shell=True)



    # print output
    print("---------- OUTPUT ------------")
    subprocess.call(f'cat {res_folder}/cmd_output.txt',shell=True)

    print("---------- RESULTS ------------")
    subprocess.call(f'cat {res_folder}/TotalBound.xml',shell=True)


