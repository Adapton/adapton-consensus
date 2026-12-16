for rep in range(4):
    for size in ([50] if rep==0 else [50,200,500,2500]):
        for shape in [0,1]:
            for k in [0,2,4]:
                print(size,k,shape)
