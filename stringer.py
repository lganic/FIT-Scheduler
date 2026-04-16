class TypeNotFound(Exception):
    pass

class TypeNotSupported(Exception):
    pass

def toString(item):
    if item==None:
        return "<stringerNoneType>"
    if type(item)==str:
        return "<stringerString>"+item+"<stringerEnd>"
    if type(item)==list:
        temp=[toString(a) for a in item]
        n=0
        while True in [chr(n) in a for a in temp]:
            n+=1
        delim=chr(n)
        out="<stringerList><"+delim+">"+temp[0]
        for a in range(1,len(temp)):
            out+=delim+temp[a]
        out+="<stringerEnd>"
        return out
    if type(item)==int:
        return "<stringerInt>"+str(item)+"<stringerEnd>"
    if type(item)==float:
        return "<stringerFloat>"+str(item)+"<stringerEnd>"
    if type(item)==tuple:
        temp=[toString(a) for a in item]
        n=0
        while True in [chr(n) in a for a in temp]:
            n+=1
        delim=chr(n)
        out="<stringerTuple><"+delim+">"+temp[0]
        for a in range(1,len(temp)):
            out+=delim+temp[a]
        out+="<stringerEnd>"
        return out
    if type(item)==bool:
        return "<stringerBool>"+str(item)+"<stringerEnd>"
    raise(TypeNotSupported(str(type(item))))

def fromString(string):
    try:
        meta=string.split("<stringer")[1].split(">")[0]
        i=string.find(">")
        dataDump=string[i+1:][::-1]
        i=dataDump.find("<")
        dataDump=dataDump[i+1:][::-1]
    except:
        raise TypeNotFound("type not found for decompiling string:",string)
    if meta=="NoneType":
        return None
    if meta=="String":
        return dataDump
    if meta=="Int":
        return int(string.split("<stringerInt>")[1].split("<stringerEnd>")[0])
    if meta=="Float":
        return float(string.split("<stringerFloat>")[1].split("<stringerEnd>")[0])
    if meta=="List":
        delim=string.split("<stringerList><")[1].split(">")[0]
        text=string.split("<"+delim+">")[1][::-1].replace("<stringerEnd>"[::-1],"",1)[::-1]
        out=[]
        for substring in text.split(delim):
            out.append(fromString(substring))
        return out
    if meta=="Tuple":
        delim=string.split("<stringerTuple><")[1].split(">")[0]
        text=string.split("<"+delim+">")[1][::-1].replace("<stringerEnd>"[::-1],"",1)[::-1]
        out=[]
        for substring in text.split(delim):
            out.append(fromString(substring))
        return tuple(out)
    if meta=="Bool":
        return (string.split("<stringerBool>")[1].split("<stringerEnd>")[0])=="True"

if __name__=="__main__":
    s1=[1,2,3]
    s2=toString(s1)
    s3=toString(s2)
    print(s3)
    s4=fromString(s3)
    print(s4)
    print(fromString(s4))
