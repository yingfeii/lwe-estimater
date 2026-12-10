import os

reslist = []
os
def rec_dir(dir):
    flist = os.listdir(dir)
    for i in flist:
        if os.path.isfile(dir+"\\"+i):
            reslist.append(dir+"\\"+i)
        elif i[:2] == "__":
            continue
        else:
            rec_dir(dir+"\\"+i)
        
rec_dir(".")
print(reslist)