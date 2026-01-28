def area(list):
    areas = []
    pi = 3.14
    for d in list:
        r = d / 2
        
        a = pi*pow(r, 2)
        areas.append(a)
    return areas

print(area([1,2,3,4]))

