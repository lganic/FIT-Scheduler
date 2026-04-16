import stringer,copy,os,time
import intelliSched


DISPLAY_EXTRA_DATA=True
TIME_MODE_FOR_STUPID_PEOPLE=False
OUTPUT_BUFFER_WIDTH=25

def multiIndex(lst,indexList):
    output=[None]*len(lst)
    for a in range(len(lst)):
        output[a]=lst[a][indexList[a]]
    return copy.copy(output)

def formatWidth(s,finalLength):
    if len(s)>finalLength:
        return s[:finalLength-3]+"..."
    if len(s)<finalLength:
        s+=" "*(finalLength-len(s))
    return s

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

def convertTime(time):
    return time[0]+time[1]/60

def testTimeRanges(t1,t2):
    v1f=convertTime(t1[0])
    v1t=convertTime(t1[1])
    v2f=convertTime(t2[0])
    v2t=convertTime(t2[1])
    return v1f<=v2t and v2f<=v1t

def hasCommonDays(d1,d2):
    for a in d1:
        if a in d2:
            return True
    return False

def testSections(sectionA,sectionB):
    if hasCommonDays(sectionA.mainDays,sectionB.mainDays) and testTimeRanges(sectionA.mainHours,sectionB.mainHours):#this tests if the main class days are good
        return False, f"The class times intersect for these classes: {sectionA.name} and {sectionB.name}"
    if not (sectionA.lab or sectionB.lab):#neither class has a lab section
        return True, 'GOOD'#because we know that the classes dont intersect, if both classes dont have a lab, we good
    if sectionA.lab and hasCommonDays(sectionA.labDays,sectionB.mainDays) and testTimeRanges(sectionA.labHours,sectionB.mainHours):
        return False, f"The lab for: {sectionA.name} intersects with class time for: {sectionB.name}"
    if sectionB.lab and hasCommonDays(sectionA.mainDays,sectionB.labDays) and testTimeRanges(sectionA.mainHours,sectionB.labHours):
        return False, f"The lab for: {sectionB.name} intersects with class time for: {sectionA.name}"
    if sectionA.lab and sectionB.lab and hasCommonDays(sectionA.labDays,sectionB.labDays) and testTimeRanges(sectionA.labHours,sectionB.labHours):
        return False, f"The lab times intersect for these classes: {sectionA.name} and {sectionB.name}"
    return True, 'GOOD'

def testSchedule(schedule):
    for num, a in enumerate(schedule):
        for b in schedule[num+1:]:
            bo, me = testSections(a,b)
            if not bo:
                return False, me
    return True, 'good'

def procTime(time):
    time=time.replace(" ","").upper()
    add=0
    stupid=False
    if "PM" in time or "AM" in time:
        stupid=True
    if "PM" in time:
        add+=12
    time=time.replace("PM","").replace("AM","")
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
    stringRange=stringRange.replace(" ","")
    fromTime=stringRange.split("-")[0]
    toTime=stringRange.split("-")[1]
    return (procTime(fromTime),procTime(toTime))

def timeToString(time):
    hour=time[0]
    minute=time[1]
    if minute!=0:
        minute=str(minute)
        if len(minute)==1:
            minute="0"+minute
        minute=":"+minute
    else:
        minute=""
    if TIME_MODE_FOR_STUPID_PEOPLE:
        if hour==0:
            return "12"+minute+" AM"
        if hour==12:
            return "12"+minute+" PM"#just so I dont have to worry about it
        if hour>12:
            hour-=12
            return str(hour)+minute+" PM"
        else:
            return str(hour)+minute+" AM"
    return str(hour)+minute

class dataTracker:
    def __init__(self):
        self.dict={}
        self.min=None
        self.max=None
    def add(self,data,num):
        if self.min==None:
            self.min=num
            self.max=num
        else:
            if num<self.min:
                self.min=num
            if num>self.max:
                self.max=num
        if not num in self.dict:
            self.dict[num]=[]
        self.dict[num].append(data)
    def get(self,num):
        return self.dict[num]
    def __iter__(self):
        for a in range(self.min,self.max+1):
            yield a

class section:
    def __init__(self,name,sString=None):
        self.name=name
        if sString==None:
            self.crn=smartInput("Class CRN? : ")
            self.lab=(smartInput("Is there a lab? (Y/N): ")=="Y")
            self.mainDays=smartInput("What days are the class? : ").upper().replace(" ","")
            self.mainHours=procTimeRange(smartInput("What are the hours of the class? : "))
            self.labDays=None
            self.labHours=None
            if self.lab:
                self.labDays=smartInput("What days are the lab? : ").upper().replace(" ","")
                self.labHours=procTimeRange(smartInput("What are the hours of the lab? : "))
        else:
            self.crn, self.lab, self.mainDays, self.mainHours, self.labDays, self.labHours=stringer.fromString(sString)
    def toString(self):
        return stringer.toString((self.crn, self.lab, self.mainDays, self.mainHours, self.labDays, self.labHours))

class sectionGroup:
    def __init__(self,sString=None):
        self.sections=[]
        if sString==None:
            self.className=smartInput("Class name? : ")
            self.sectionCount=smartInput("How many sections? : ",intType=True)
            for a in range(self.sectionCount):
                self.sections.append(section(self.className))
        else:
            output=stringer.fromString(sString)
            self.className=output[0]
            self.sectionCount=output[1]
            for text in output[2:]:
                self.sections.append(section(self.className,sString=text))
    def toString(self):
        output=[self.className,self.sectionCount]
        for sect in self.sections:
            output.append(sect.toString())
        return stringer.toString(output)

class classList:
    def __init__(self,sString=None):
        self.sectionGroups=[]
        if sString==None:
            self.classCount=smartInput("number of classes? : ",intType=True)
            for c in range(self.classCount):
                print("For class {a}:".format(a=(c+1)))
                self.sectionGroups.append(sectionGroup())
        else:
            output=stringer.fromString(sString)
            self.classCount=output[0]
            for text in output[1:]:
                self.sectionGroups.append(sectionGroup(sString=text))
    def toString(self):
        output=[self.classCount]
        for a in self.sectionGroups:
            output.append(a.toString())
        return stringer.toString(output)
    def getAllPossibleSchedules(self,detail=True):
        numCom=1
        for sg in self.sectionGroups:
            numCom*=sg.sectionCount
        if detail:
            print("Testing {com} combinations of classes".format(com=numCom))
        trackers=[0]*self.classCount
        sched=[None]*self.classCount
        output=[]
        for test in range(numCom):
            if detail:
                print("Testing {a}/{b}".format(a=(test+1),b=numCom),end=" ")
            for num, sg in enumerate(self.sectionGroups):
                sched[num]=sg.sections[trackers[num]]
            good, message = testSchedule(sched)
            if good:
                output.append(copy.deepcopy(sched))
                if detail:
                    print("GOOD")
            elif detail:
                print("FAILURE")
                print(message)
            trackers[0]+=1
            for a in range(len(trackers)-1):
                if trackers[a]==self.sectionGroups[a].sectionCount:
                    trackers[a]=0
                    trackers[a+1]+=1
        return output
    def possibleScheduleListLength(self):
        numCom=1
        for sg in self.sectionGroups:
            numCom*=sg.sectionCount
        return numCom

class timeTracker:
    def __init__(self,ch):
        self.ch=ch
        self.lst=[]
    def add(self,timeRange):
        def c(t):
            min=t[1]
            hor=t[0]
            if min>=30:
                hor+=1
            return hor
        v1=c(timeRange[0])
        v2=c(timeRange[1])
        if len(self.lst)==0:
            self.lst.append((v1,v2))
        else:
            index=0
            while self.lst[index][0]<v1:
                index+=1
                if index==len(self.lst):
                    break
            self.lst.insert(index,(v1,v2))
    def get(self):
        if DISPLAY_EXTRA_DATA:
            out=f"{self.ch}: "
            for a in self.lst:
                out+=str(a[0])+"-"+str(a[1])+" "
            return out.strip()
        return ""

def main():
    if not os.path.exists("OutputFolder"):
        print("creating OutputFolder directory...")
        os.mkdir("OutputFolder")
    print("Scheduler by Logan B")
    while True:
        print("What do you want to do?\n1) Create a new class list.\n2) Create a schedule from a class list.\n3) compare different class lists to create maximum overlap\n4) Find schedule after minimum time\n5) Generate power sleeper wet dream\n6) Add class to schedule\n7) Remove class from schedule\n8) Clear screen\n9) Run full intelliSched\n10) Check class availability\n11) Exit")
        opt=smartInput("Option? : ",intType=True)
        if opt==8:
            os.system("cls")
        if opt==11:
            print("Okay, goodbye!")
            exit()
        if opt==1:
            name=smartInput("What do you want to call this list? : ")
            if not os.path.exists("schedules"):
                print("creating schedules directory...")
                os.mkdir("schedules")
            name = os.path.join('schedules', name)
            while os.path.exists(name):
                print("This class list already exists, do you want to delete it?")
                b=smartInput("Y/N : ")=="Y"
                if b:
                    print("Got it, deleting file")
                    os.remove(name)
                else:
                    name=smartInput("What would you like to call it instead? :")
            print("Alright now lets get the information I need")
            cl=classList()
            print("Information recorded, im saving it now...")
            f=open(name,"w",encoding="utf-8")
            f.write(cl.toString())
            f.close()
            print("All done! you can now use this class list normally")
        if opt==2:
            valid=False
            while not valid:
                valid=True
                print("This is the list of class lists I have")
                lst=os.listdir("schedules")
                for n, a in enumerate(lst):
                    print("{n} - {s}".format(n=(n+1),s=(a.split(".")[0])))
                opt=smartInput("Which should I use? : ",intType=True)
                if opt<0 or (opt-1)>=len(lst):
                    valid=False
                    print("This number is outside of the range of values")
            name=lst[opt-1]
            text=open(os.path.join('schedules', name),"r",encoding="utf-8").read()
            cl=classList(sString=text)
            print("Class list loaded")
            scheds=cl.getAllPossibleSchedules()
            print("Found",len(scheds),"possible schedules",cl.possibleScheduleListLength()-len(scheds),"schedules were eliminated")
            totalBufferWidth=cl.classCount*(OUTPUT_BUFFER_WIDTH+1)
            f=open(os.path.join('OutputFolder', name + '.txt'), "w", encoding="utf-8")
            for num, sched in enumerate(scheds):
                tt={"M":timeTracker("M"),"T":timeTracker("T"),"W":timeTracker("W"),"R":timeTracker("R"),"F":timeTracker("F")}
                for temp in sched:
                    for day in temp.mainDays:
                        tt[day].add(temp.mainHours)
                    if temp.lab:
                        for day in temp.labDays:
                            tt[day].add(temp.labHours)
                f.write('―'*totalBufferWidth+"\n")
                f.write("Schedule "+str(num+1)+"\n")
                f.write("―"*totalBufferWidth+"\n")
                for a in sched:
                    f.write(formatWidth(a.name,OUTPUT_BUFFER_WIDTH)+'|')
                f.write(tt["M"].get()+"\n")
                for a in sched:
                    f.write(formatWidth("CRN:"+str(a.crn),OUTPUT_BUFFER_WIDTH)+'|')
                f.write(tt["T"].get()+"\n")
                for a in sched:
                    f.write(formatWidth("Class days:"+str(a.mainDays),OUTPUT_BUFFER_WIDTH)+'|')
                f.write(tt["W"].get()+"\n")
                for a in sched:
                    f.write(formatWidth("From "+timeToString(a.mainHours[0])+" To "+timeToString(a.mainHours[1]),OUTPUT_BUFFER_WIDTH)+'|')
                f.write(tt["R"].get()+"\n")
                for a in sched:
                    if a.lab:
                        f.write(formatWidth("Lab days:"+str(a.labDays),OUTPUT_BUFFER_WIDTH)+'|')
                    else:
                        f.write(" "*OUTPUT_BUFFER_WIDTH+'|')
                f.write(tt["F"].get()+"\n")
                for a in sched:
                    if a.lab:
                        f.write(formatWidth("From "+timeToString(a.labHours[0])+" To "+timeToString(a.labHours[1]),OUTPUT_BUFFER_WIDTH)+'|')
                    else:
                        f.write(" "*OUTPUT_BUFFER_WIDTH+'|')
                f.write("\n")
                f.write("―"*totalBufferWidth+"\n")
                print('―'*totalBufferWidth)
                print("Schedule",num+1)
                print("―"*totalBufferWidth)
                for n in range(cl.classCount):
                    print(formatWidth(cl.sectionGroups[n].className,OUTPUT_BUFFER_WIDTH)+'|',end="")
                print(tt["M"].get())
                for a in sched:
                    print(formatWidth("CRN:"+str(a.crn),OUTPUT_BUFFER_WIDTH)+'|',end="")
                print(tt["T"].get())
                for a in sched:
                    print(formatWidth("Class days:"+str(a.mainDays),OUTPUT_BUFFER_WIDTH)+'|',end="")
                print(tt["W"].get())
                for a in sched:
                    print(formatWidth("From "+timeToString(a.mainHours[0])+" To "+timeToString(a.mainHours[1]),OUTPUT_BUFFER_WIDTH)+'|',end="")
                print(tt["R"].get())
                for a in sched:
                    if a.lab:
                        print(formatWidth("Lab days:"+str(a.labDays),OUTPUT_BUFFER_WIDTH)+'|',end="")
                    else:
                        print(" "*OUTPUT_BUFFER_WIDTH+'|',end="")
                print(tt["F"].get())
                for a in sched:
                    if a.lab:
                        print(formatWidth("From "+timeToString(a.labHours[0])+" To "+timeToString(a.labHours[1]),OUTPUT_BUFFER_WIDTH)+'|',end="")
                    else:
                        print(" "*OUTPUT_BUFFER_WIDTH+'|',end="")
                print("")
                print("―"*totalBufferWidth)
            opt=None
            f.close()
        if opt==3:
            v=smartInput("How many class lists do you want to compare?",intType=True)
            print("Alright lets pick out the lists you want")
            lstNames=[]
            for a in range(v):
                valid=False
                while not valid:
                    valid=True
                    print("This is the list of class lists I have")
                    lst=os.listdir("schedules")
                    for n, a in enumerate(lst):
                        print("{n} - {s}".format(n=(n+1),s=(a.split(".")[0])))
                    opt=smartInput("Which should I use? : ",intType=True)
                    if opt<0 or (opt-1)>=len(lst):
                        valid=False
                        print("This number is outside of the range of values")
                name=lst[opt-1]
                lstNames.append(name)
            print("Loading all class lists")
            cl=[]
            for a in lstNames:
                text=open(os.path.join('schedules', a), "r",encoding="utf-8").read()
                cl.append(classList(sString=text))
            print("Calculating all possbile schedules")
            posScheds=[]
            for c in cl:
                posScheds.append(c.getAllPossibleSchedules())
            del cl
            lstNames
            ScheduleSets=dataTracker()
            trackers=[0]*len(posScheds)
            totalCount=1
            for a in posScheds:
                totalCount*=len(a)
            print("Calculating",totalCount,"possible permutations of input schedules")
            for a in range(totalCount):
                if a%100==0:
                    print("Calculating {a}/{b}".format(a=(a+1),b=totalCount))
                classTrack={}
                set=multiIndex(posScheds,trackers)
                for person in set:
                    for c in person:
                        if not c.crn in classTrack:
                            classTrack[c.crn]=0
                        else:
                            classTrack[c.crn]+=1
                totalsum=0
                trackers[0]+=1
                for a in range(len(trackers)-1):
                    if trackers[a]==len(posScheds[a]):
                        trackers[a]=0
                        trackers[a+1]+=1
                for a in classTrack:
                    totalsum+=classTrack[a]
                ScheduleSets.add(copy.copy(set),totalsum)
            print("Calculations finished")
            print("Scores are as follows:")
            for num in ScheduleSets:
                print("{num} Overlaps: {g} Possible Schedule Combinations".format(num=num,g=len(ScheduleSets.get(num))))
            folderName="scheduler"+str(int(time.time()))
            print("I am currently writing the output to folder")
            print("OUTPUT FOLDER NAME:",folderName)
            print("These will only be the schedules with more than one overlap, since others can just be generated independently")
            print("This is in the interest of making the data easier to sift through")
            os.mkdir(os.path.join('OutputFolder', folderName))
            ls=list(ScheduleSets)
            if 0 in ls:
                ls.remove(0)
            for a in ls:
                fdest = os.path.join('OutputFolder', folderName, str(a) + "_Overlaps")
                os.mkdir(fdest)
                v=1
                for solution in ScheduleSets.get(a):
                    f=open(os.path.join(fdest, 'Solution' + str(v) + '.txt'),"w",encoding="utf-8")
                    v+=1
                    for num, sched in enumerate(solution):
                        totalBufferWidth=len(sched)*(OUTPUT_BUFFER_WIDTH+1)
                        f.write('―'*totalBufferWidth+"\n")
                        f.write("Schedule for "+lstNames[num]+"\n")
                        f.write("―"*totalBufferWidth+"\n")
                        tt={"M":timeTracker("M"),"T":timeTracker("T"),"W":timeTracker("W"),"R":timeTracker("R"),"F":timeTracker("F")}
                        for temp in sched:
                            for day in temp.mainDays:
                                tt[day].add(temp.mainHours)
                            if temp.lab:
                                for day in temp.labDays:
                                    tt[day].add(temp.labHours)
                        for a in sched:
                            f.write(formatWidth(a.name,OUTPUT_BUFFER_WIDTH)+'|')
                        f.write("\n")
                        for a in sched:
                            f.write(formatWidth("CRN:"+str(a.crn),OUTPUT_BUFFER_WIDTH)+'|')
                        f.write("\n")
                        for a in sched:
                            f.write(formatWidth("Class days:"+str(a.mainDays),OUTPUT_BUFFER_WIDTH)+'|')
                        f.write("\n")
                        for a in sched:
                            f.write(formatWidth("From "+timeToString(a.mainHours[0])+" To "+timeToString(a.mainHours[1]),OUTPUT_BUFFER_WIDTH)+'|')
                        f.write("\n")
                        for a in sched:
                            if a.lab:
                                f.write(formatWidth("Lab days:"+str(a.labDays),OUTPUT_BUFFER_WIDTH)+'|')
                            else:
                                f.write(" "*OUTPUT_BUFFER_WIDTH+'|')
                        f.write("\n")
                        for a in sched:
                            if a.lab:
                                f.write(formatWidth("From "+timeToString(a.labHours[0])+" To "+timeToString(a.labHours[1]),OUTPUT_BUFFER_WIDTH)+'|')
                            else:
                                f.write(" "*OUTPUT_BUFFER_WIDTH+'|')
                        f.write("\n")
                        f.write("―"*totalBufferWidth+"\n")
                    f.close()
            print("Finished!")
        if opt==4:
            valid=False
            while not valid:
                valid=True
                print("This is the list of class lists I have")
                lst=os.listdir("schedules")
                for n, a in enumerate(lst):
                    print("{n} - {s}".format(n=(n+1),s=(a.split(".")[0])))
                opt=smartInput("Which should I use? : ",intType=True)
                if opt<0 or (opt-1)>=len(lst):
                    valid=False
                    print("This number is outside of the range of values")
            tim=convertTime(procTime(smartInput("What time do you want your classes to be after? : ")))
            name=lst[opt-1]
            text=open(os.path.join('schedules', name),"r",encoding="utf-8").read()
            cl=classList(sString=text)
            print("Class list loaded")
            scheds=cl.getAllPossibleSchedules()
            print("Found",len(scheds),"possible schedules",cl.possibleScheduleListLength()-len(scheds),"schedules were eliminated")
            print("Applying time rule")
            index=0
            tally=0
            while index<len(scheds):
                b=True
                for item in scheds[index]:
                    if convertTime(item.mainHours[0])<tim:
                        b=False
                        break
                    if item.lab and convertTime(item.labHours[0])<tim:
                        b=False
                        break
                if not b:
                    tally+=1
                    scheds.pop(index)
                    index-=1
                index+=1
            print("removed",tally,"classes from list")
            totalBufferWidth=cl.classCount*(OUTPUT_BUFFER_WIDTH+1)
            f=open(os.path.join('OutputFolder', name + '.txt'),"w",encoding="utf-8")
            for num, sched in enumerate(scheds):
                tt={"M":timeTracker("M"),"T":timeTracker("T"),"W":timeTracker("W"),"R":timeTracker("R"),"F":timeTracker("F")}
                for temp in sched:
                    for day in temp.mainDays:
                        tt[day].add(temp.mainHours)
                    if temp.lab:
                        for day in temp.labDays:
                            tt[day].add(temp.labHours)
                f.write('―'*totalBufferWidth+"\n")
                f.write("Schedule "+str(num+1)+"\n")
                f.write("―"*totalBufferWidth+"\n")
                for a in sched:
                    f.write(formatWidth(a.name,OUTPUT_BUFFER_WIDTH)+'|')
                f.write(tt["M"].get()+"\n")
                for a in sched:
                    f.write(formatWidth("CRN:"+str(a.crn),OUTPUT_BUFFER_WIDTH)+'|')
                f.write(tt["T"].get()+"\n")
                for a in sched:
                    f.write(formatWidth("Class days:"+str(a.mainDays),OUTPUT_BUFFER_WIDTH)+'|')
                f.write(tt["W"].get()+"\n")
                for a in sched:
                    f.write(formatWidth("From "+timeToString(a.mainHours[0])+" To "+timeToString(a.mainHours[1]),OUTPUT_BUFFER_WIDTH)+'|')
                f.write(tt["R"].get()+"\n")
                for a in sched:
                    if a.lab:
                        f.write(formatWidth("Lab days:"+str(a.labDays),OUTPUT_BUFFER_WIDTH)+'|')
                    else:
                        f.write(" "*OUTPUT_BUFFER_WIDTH+'|')
                f.write(tt["F"].get()+"\n")
                for a in sched:
                    if a.lab:
                        f.write(formatWidth("From "+timeToString(a.labHours[0])+" To "+timeToString(a.labHours[1]),OUTPUT_BUFFER_WIDTH)+'|')
                    else:
                        f.write(" "*OUTPUT_BUFFER_WIDTH+'|')
                f.write("\n")
                f.write("―"*totalBufferWidth+"\n")
                print('―'*totalBufferWidth)
                print("Schedule",num+1)
                print("―"*totalBufferWidth)
                for n in range(cl.classCount):
                    print(formatWidth(cl.sectionGroups[n].className,OUTPUT_BUFFER_WIDTH)+'|',end="")
                print(tt["M"].get())
                for a in sched:
                    print(formatWidth("CRN:"+str(a.crn),OUTPUT_BUFFER_WIDTH)+'|',end="")
                print(tt["T"].get())
                for a in sched:
                    print(formatWidth("Class days:"+str(a.mainDays),OUTPUT_BUFFER_WIDTH)+'|',end="")
                print(tt["W"].get())
                for a in sched:
                    print(formatWidth("From "+timeToString(a.mainHours[0])+" To "+timeToString(a.mainHours[1]),OUTPUT_BUFFER_WIDTH)+'|',end="")
                print(tt["R"].get())
                for a in sched:
                    if a.lab:
                        print(formatWidth("Lab days:"+str(a.labDays),OUTPUT_BUFFER_WIDTH)+'|',end="")
                    else:
                        print(" "*OUTPUT_BUFFER_WIDTH+'|',end="")
                print(tt["F"].get())
                for a in sched:
                    if a.lab:
                        print(formatWidth("From "+timeToString(a.labHours[0])+" To "+timeToString(a.labHours[1]),OUTPUT_BUFFER_WIDTH)+'|',end="")
                    else:
                        print(" "*OUTPUT_BUFFER_WIDTH+'|',end="")
                print("")
                print("―"*totalBufferWidth)
            f.close()
        if opt==5:
            valid=False
            while not valid:
                valid=True
                print("This is the list of class lists I have")
                lst=os.listdir("schedules")
                for n, a in enumerate(lst):
                    print("{n} - {s}".format(n=(n+1),s=(a.split(".")[0])))
                opt=smartInput("Which should I use? : ",intType=True)
                if opt<0 or (opt-1)>=len(lst):
                    valid=False
                    print("This number is outside of the range of values")
            tim=0
            print("Calculating...")
            name=lst[opt-1]
            text=open(os.path.join('schedules', name),"r",encoding="utf-8").read()
            cl=classList(sString=text)
            scheds=[None]
            backup=cl.getAllPossibleSchedules(detail=False)
            minute=0
            while len(scheds)>0:
                minute+=1
                tim=convertTime((0,minute))
                scheds=copy.copy(backup)
                index=0
                tally=0
                while index<len(scheds):
                    b=True
                    for item in scheds[index]:
                        if convertTime(item.mainHours[0])<tim:
                            b=False
                            break
                        if item.lab and convertTime(item.labHours[0])<tim:
                            b=False
                            break
                    if not b:
                        tally+=1
                        scheds.pop(index)
                        index-=1
                    index+=1
            minute-=1
            tim=convertTime((0,minute))
            index=0
            scheds=copy.copy(backup)
            while index<len(scheds):
                b=True
                for item in scheds[index]:
                    if convertTime(item.mainHours[0])<tim:
                        b=False
                        break
                    if item.lab and convertTime(item.labHours[0])<tim:
                        b=False
                        break
                if not b:
                    scheds.pop(index)
                    index-=1
                index+=1
            hour=int(minute/60)
            minute=minute%60
            ms=str(minute)[:2]
            if len(ms)==1:
                ms="0"+ms
            print("Removed",len(backup)-len(scheds),"from the initial list")
            print("Removed",cl.possibleScheduleListLength()-len(scheds),"schedules total")
            print("The earliest class you have is at {h}:{m}".format(h=hour,m=ms))
            totalBufferWidth=cl.classCount*(OUTPUT_BUFFER_WIDTH+1)
            f=open(os.path.join('OutputFolder', name + '.txt'),"w",encoding="utf-8")
            for num, sched in enumerate(scheds):
                tt={"M":timeTracker("M"),"T":timeTracker("T"),"W":timeTracker("W"),"R":timeTracker("R"),"F":timeTracker("F")}
                for temp in sched:
                    for day in temp.mainDays:
                        tt[day].add(temp.mainHours)
                    if temp.lab:
                        for day in temp.labDays:
                            tt[day].add(temp.labHours)
                f.write('―'*totalBufferWidth+"\n")
                f.write("Schedule "+str(num+1)+"\n")
                f.write("―"*totalBufferWidth+"\n")
                for a in sched:
                    f.write(formatWidth(a.name,OUTPUT_BUFFER_WIDTH)+'|')
                f.write(tt["M"].get()+"\n")
                for a in sched:
                    f.write(formatWidth("CRN:"+str(a.crn),OUTPUT_BUFFER_WIDTH)+'|')
                f.write(tt["T"].get()+"\n")
                for a in sched:
                    f.write(formatWidth("Class days:"+str(a.mainDays),OUTPUT_BUFFER_WIDTH)+'|')
                f.write(tt["W"].get()+"\n")
                for a in sched:
                    f.write(formatWidth("From "+timeToString(a.mainHours[0])+" To "+timeToString(a.mainHours[1]),OUTPUT_BUFFER_WIDTH)+'|')
                f.write(tt["R"].get()+"\n")
                for a in sched:
                    if a.lab:
                        f.write(formatWidth("Lab days:"+str(a.labDays),OUTPUT_BUFFER_WIDTH)+'|')
                    else:
                        f.write(" "*OUTPUT_BUFFER_WIDTH+'|')
                f.write(tt["F"].get()+"\n")
                for a in sched:
                    if a.lab:
                        f.write(formatWidth("From "+timeToString(a.labHours[0])+" To "+timeToString(a.labHours[1]),OUTPUT_BUFFER_WIDTH)+'|')
                    else:
                        f.write(" "*OUTPUT_BUFFER_WIDTH+'|')
                f.write("\n")
                f.write("―"*totalBufferWidth+"\n")
                print('―'*totalBufferWidth)
                print("Schedule",num+1)
                print("―"*totalBufferWidth)
                for n in range(cl.classCount):
                    print(formatWidth(cl.sectionGroups[n].className,OUTPUT_BUFFER_WIDTH)+'|',end="")
                print(tt["M"].get())
                for a in sched:
                    print(formatWidth("CRN:"+str(a.crn),OUTPUT_BUFFER_WIDTH)+'|',end="")
                print(tt["T"].get())
                for a in sched:
                    print(formatWidth("Class days:"+str(a.mainDays),OUTPUT_BUFFER_WIDTH)+'|',end="")
                print(tt["W"].get())
                for a in sched:
                    print(formatWidth("From "+timeToString(a.mainHours[0])+" To "+timeToString(a.mainHours[1]),OUTPUT_BUFFER_WIDTH)+'|',end="")
                print(tt["R"].get())
                for a in sched:
                    if a.lab:
                        print(formatWidth("Lab days:"+str(a.labDays),OUTPUT_BUFFER_WIDTH)+'|',end="")
                    else:
                        print(" "*OUTPUT_BUFFER_WIDTH+'|',end="")
                print(tt["F"].get())
                for a in sched:
                    if a.lab:
                        print(formatWidth("From "+timeToString(a.labHours[0])+" To "+timeToString(a.labHours[1]),OUTPUT_BUFFER_WIDTH)+'|',end="")
                    else:
                        print(" "*OUTPUT_BUFFER_WIDTH+'|',end="")
                print("")
                print("―"*totalBufferWidth)
            f.close()
        if opt==6:
            valid=False
            while not valid:
                valid=True
                print("This is the list of class lists I have")
                lst=os.listdir("schedules")
                for n, a in enumerate(lst):
                    print("{n} - {s}".format(n=(n+1),s=(a.split(".")[0])))
                opt=smartInput("Which should I use? : ",intType=True)
                if opt<0 or (opt-1)>=len(lst):
                    valid=False
                    print("This number is outside of the range of values")
            name=lst[opt-1]
            text=open(os.path.join('schedules', name),"r",encoding="utf-8").read()
            cl=classList(sString=text)
            print("Class list loaded")
            print("Now enter class you want")
            nG=sectionGroup()
            cl.sectionGroups.append(nG)
            cl.classCount+=1
            name=smartInput("What do you want to call this new list? : ")
            print("Information recorded, im saving it now...")
            f=open(os.path.join('schedules', name), "w",encoding="utf-8")
            f.write(cl.toString())
            f.close()
            print("All done! you can now use this class list normally")
        if opt==7:
            valid=False
            while not valid:
                valid=True
                print("This is the list of class lists I have")
                lst=os.listdir("schedules")
                for n, a in enumerate(lst):
                    print("{n} - {s}".format(n=(n+1),s=(a.split(".")[0])))
                opt=smartInput("Which should I use? : ",intType=True)
                if opt<0 or (opt-1)>=len(lst):
                    valid=False
                    print("This number is outside of the range of values")
            name=lst[opt-1]
            text=open(os.path.join('schedules', name),"r",encoding="utf-8").read()
            cl=classList(sString=text)
            print("Class list loaded")
            valid=False
            while not valid:
                valid=True
                for n, gP in enumerate(cl.sectionGroups):
                    print(f"{n+1} - {gP.className}")
                opt=smartInput("Which class to remove? : ",intType=True)
                if opt<0 or (opt-1)>=cl.classCount:
                    valid=False
                    print("This number is outside of the range of values")
            cl.sectionGroups.pop(opt-1)
            cl.classCount-=1
            name=smartInput("What do you want to call this new list? : ")
            print("Information recorded, im saving it now...")
            f=open(os.path.join('schedules', name),"w",encoding="utf-8")
            f.write(cl.toString())
            f.close()
            print("All done! you can now use this class list normally")
        if opt == 9:
            intelliSched.main()
        if opt == 10:
            class_name = smartInput('What class do you want to check for? : ')
            print('Hold on a second while I check the online lists...')
            seasons = intelliSched.check_class_available(class_name)
            if len(seasons) == 0:
                print('This class does not seem to be available, perhaps check your spelling?')
            elif len(seasons) == 1:
                print(f'This class is only available in the {seasons[0].title()} semester')
            else:
                print('This class is available in the following semesters:')
                for season in seasons:
                    print(' - ', season.title())



if __name__=="__main__":
    main()
