import json,os,sys

def gen_bench_conf(filepath:str,folder:str,debug):

    # check for correct cwd
    sub_path="/testcases/batch_testing"
    if(os.getcwd()[-len(sub_path):]!=sub_path):
        print(f"This script can only be run from ${{main_folder}}{sub_path}/")
        exit(1)

    # Check if file already exists
    if(os.path.isfile(filepath)):
        print(f"file {filepath} already exists")
        exit(1)


    # check config folder exists
    if(not os.path.isdir(folder)):
        print(f"folder {folder} not found")
        exit(1)

    testcases=dict()
    path_stack=[folder]
    pointer_stack=[testcases]
    n=0
    while len(path_stack)>0 and n<3:
        #print(path_stack)
        for root,dirs,files in os.walk(os.path.join(path_stack[-1])):
            #print(root)
            path_stack=path_stack[:-1]
            folder=pointer_stack[-1]
            pointer_stack=pointer_stack[:-1]
            folder['enable']=True

            #filter out build folders
            dirs2=dirs
            dirs=[]
            for dir in dirs2:
                if(os.path.basename(dir)!="build"):
                    dirs.append(dir)
            
            if(len(files)>0 and len(dirs)==0):
                folder['enable']= not debug
                folder['path']=root
                folder['code_files']=[]
                for testcase in files:
                    if(testcase[-2:]=='.c'):
                        folder['code_files'].append(os.path.join(root,testcase))
            for dir in dirs:
                path_stack.append(os.path.join(root,dir))
                dir_dict=dict()
                pointer_stack.append(dir_dict)
                folder[dir]=dir_dict
            #print(path_stack)
            break
        #n=n+1
    
    configs = {}
    for root,dirs,files in os.walk('./test_microarch_configs'):
        for i in files:
            _,name =os.path.split(i)
            name,ext = os.path.splitext(name)
            if(ext=='.json'):
                configs[name]=not debug
        break

    
    f=open(filepath,'w')
    f.write(json.dumps(testcases,indent=4))
    f.close()

    print("WARNING: due to inconsistencies in the storage structure of benchmarks we can not guarantee that the generated config is complete and correct.\nPLEASE CHECK CONFIG MANUALLY!")

        