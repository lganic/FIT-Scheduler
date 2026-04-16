import stringer
from rqc import cacher
import os

GLOBAL_CACHER = cacher()

class progressBar:#just a progess bar, dont worry about this code
    def __init__(self,maxVal,width=100,barChar='='):
        global time
        import time
        class avgTracker:
            def __init__(self):
                self.t=(0,0)
            def update(self,v):
                self.t=(self.t[0]+v,self.t[1]+1)
                return self.t[0]/self.t[1]
        self.maxVal=maxVal
        self.width=width
        self.barChar=barChar
        self.lastString=""
        self.lastUpdateTime=time.time()
        self.tracker=avgTracker()
    def update(self,value):
        currentTime=time.time()
        updateTime=currentTime-self.lastUpdateTime
        self.lastUpdateTime=currentTime
        lastLen=len(self.lastString)
        currentStr='|'
        v=int(self.width*value/self.maxVal)
        currentStr+=self.barChar*v
        currentStr+=' '*(self.width-v)
        currentStr+='| Remaining: '
        avg=self.tracker.update(updateTime)
        def fTime(seconds):#format time in seconds to hr:min:sec or min:sec or just sec
            if seconds>60:
                return fTime(seconds/60)+':'+str(int(seconds%60)).rjust(2,'0')
            return str(int(seconds%60))
        currentStr+=fTime(avg*(self.maxVal-value))
        if currentStr!=self.lastString:
            print(" "*lastLen+"\b"*lastLen+currentStr+'\b'*len(currentStr),end="",flush=True)
            self.lastString=currentStr

def procTime(time):
    time=time.replace(" ","").upper()
    add=0
    stupid=False
    if "PM" in time or "AM" in time:
        stupid=True
    if "PM" in time:
        add+=12
    time=''.join([ch for ch in time if ch in "0123456789:"])
    hour=None
    minute=None
    if ":" in time:
        hour=int(time.split(":")[0])
        minute=int(time.split(":")[1])
    else:
        if len(time)<=2:
            hour=int(time)
            minute=0
        elif len(time)==3:
            hour=int(time[0])
            minute=int(time[1:])
        else:
            hour=int(time[:2])
            minute=int(time[2:])
    if stupid and hour==12:
        hour=add
    else:
        hour+=add
    return (hour,minute)

def procTimeRange(stringRange):
    try:
        stringRange=stringRange.replace(" ","")
        fromTime=stringRange.split("-")[0]
        toTime=stringRange.split("-")[1]
        return (procTime(fromTime),procTime(toTime))
    except:
        print('Problem with string range: ' + stringRange)
        raise ValueError('sfj')

class section:
    def __init__(self,HTML):
        HTML=HTML.replace("</td>","")
        l=HTML.split("<td>")[1:]
        offset = 0
        if len(l) == 12:
            # Collosally stupid design from fit. Equally stupid fix
            offset = 1
        self.crn=l[0].strip()
        self.name=l[1].strip()
        self.desc=l[4].split("</i>")[1].split(" </span>")[0].strip()
        portions=l[6 + offset].count("<br />")
        dayList=l[6 + offset].split("<br />")[:-1]
        timeList=l[7 + offset].split("<br />")[:-1]
        tmp = ''.join([c for c in l[10 + offset].replace("</","") if c in "0123456789/"])
        quant, _, cap = tmp.partition('/')
        try:
            quant=int(quant)
            cap=int(cap)
        except:
            print('An error occured when calculating the class capacity.')
            print(l[10])
            print('LENLENLEN',len(l))
            print(tmp)
            print(l)
            raise ValueError('Passing')
        self.warning=False
        # if quant >= cap:
        #     self.warning=True
        #     self.mainDays=""
        #     self.mainHours=((0,0),(0,0))
        #     return
        self.lab=False
        self.labDays=None
        self.labHours=None
        if portions==0 or len(timeList)==0 or len(dayList)==0:
            self.warning=True
            self.mainDays=""
            self.mainHours=((0,0),(0,0))
            return
        self.mainDays=dayList[0].replace(" ","").replace("\n","")
        self.mainHours=procTimeRange(timeList[0])
        if portions==2:
            self.labDays=dayList[1].replace(" ","").replace("\n","")
            self.labHours=procTimeRange(timeList[1])
            if len(self.labDays)>len(self.mainDays):
                tD=self.labDays
                self.labDays=self.mainDays
                self.mainDays=tD
                tH=self.labHours
                self.labHours=self.mainHours
                self.mainHours=tH
            self.lab=True
    def __repr__(self):
        s=f"crn:{self.crn} name:{self.name} day:{self.mainDays} times:{self.mainHours}"
        if self.lab:
            s+=f"lab:{self.labDays} times:{self.labHours}"
        return s
    def toString(self):
        return stringer.toString((self.crn, self.lab, self.mainDays, self.mainHours, self.labDays, self.labHours))

class sectionGroup:
    def __init__(self):
        self.sections=[]
        self.className="ERR:Name not found"
        self.nameFound=False
        self.sectionCount=0
    def __add__(self,s):
        if not s.warning:
            if not self.nameFound:
                self.className=s.desc
            self.sectionCount+=1
            self.sections.append(s)
        else:
            print("NOT SET")
        return self
    def toString(self):
        output=[self.className,self.sectionCount]
        for sect in self.sections:
            output.append(sect.toString())
        return stringer.toString(output)


class classList:
    def __init__(self,sString=None):
        self.sectionGroups=[]
        self.classCount=0
    def __add__(self,sG):
        self.classCount+=1
        self.sectionGroups.append(sG)
        return self
    def toString(self):
        output=[self.classCount]
        for a in self.sectionGroups:
            output.append(a.toString())
        return stringer.toString(output)

def smartInput(st,intType=False):
    print("")
    o=""
    while o=="":
        o=input(st)
        if o!="" and intType and not o.isdigit():
            print("Oops! a number is required for this field")
            o=""
    if intType:
        return int(o)
    return o


def check_class_available(name):
    outputs = []
    for season in ('fall', 'spring', 'summer'):
        page=1
        site=f"https://apps.fit.edu/schedule/main-campus/{season}?query=&page={page}"
        content = GLOBAL_CACHER.lookup(site)
        # s=requests.get(site,verify=False)
        pageCount=int(content.split("?query=&amp;page=")[-2].split('"')[0])
        sections=[]
        pB=progressBar(pageCount)
        for page in range(1,pageCount+1):
            pB.update(page)
            site=f"https://apps.fit.edu/schedule/main-campus/{season}?query=&page={page}"
            content = GLOBAL_CACHER.lookup(site)
            # s=requests.get(site,verify=False)
            classes=content.split("<tr>")[2:-1]
            for sectText in classes:
                try:
                    sections.append(section(sectText))
                except:
                    print("An error occurrred")
                    print(sectText)
                    sections.append(section(sectText))
        clName = name
        ident=clName.split(",")[0].upper()
        newGroup=sectionGroup()
        for fS in sections:
            if fS.name.replace(" ","")==ident.replace(" ",""):
                newGroup=newGroup+fS
        if newGroup.sectionCount > 0:
            print(f'\nFound {newGroup.sectionCount} sections for the class: {newGroup.className}')
            outputs.append(season)
    print()
    return outputs

def main():
    schedName=smartInput("Schedule name:")
    s=''
    while s.lower()!="fall" and s.lower()!="spring" and s.lower()!='summer':
        s=input("Fall, Spring, or Summer semester? : ")
        if s.lower()!="fall" and s.lower()!="spring" and s.lower()!='summer':
            print("Enter valid semester")
    s = s.lower()
    cLst=[]
    cN=smartInput("Number of classes? : ",intType=True)
    print("Sample Class: ECE 2112")
    for a in range(cN):
        tmp = smartInput(f"Class {a+1} :")
        tmp = ' '.join(tmp.split(' ')[:2])
        cLst.append(tmp)
    season=s
    print("Fetching class list")
    page=1
    site=f"https://apps.fit.edu/schedule/main-campus/{season}?query=&page={page}"
    content = GLOBAL_CACHER.lookup(site)
    # s=requests.get(site,verify=False)
    pageCount=int(content.split("?query=&amp;page=")[-2].split('"')[0])
    sections=[]
    pB=progressBar(pageCount)
    for page in range(1,pageCount+1):
        pB.update(page)
        site=f"https://apps.fit.edu/schedule/main-campus/{season}?query=&page={page}"
        content = GLOBAL_CACHER.lookup(site)
        # s=requests.get(site,verify=False)
        classes=content.split("<tr>")[2:-1]
        for sectText in classes:
            try:
                sections.append(section(sectText))
            except:
                print("An error occurrred")
                print(sectText)
                sections.append(section(sectText))
    print("Available classes captured")
    print("Generating schedule file...")
    cL=classList()
    for clName in cLst:
        ident=clName.split(",")[0].upper()
        print(f"Adding {ident} to schedule...")
        newGroup=sectionGroup()
        for fS in sections:
            if fS.name.replace(" ","")==ident.replace(" ",""):
                newGroup=newGroup+fS
        cL=cL+newGroup
        print(f"Done, {newGroup.sectionCount} sections added")
    print("Done")
    print("Saving...")
    outStr=cL.toString()
    f=open(os.path.join('schedules', schedName), 'w')
    f.write(outStr)
    f.close()
    print("Done")




if __name__=="__main__":
    main()

#    <a class="item" href="https://apps.fit.edu/schedule/main-campus/fall?query=&amp;page=55">55
#    </a><a class="icon item"
