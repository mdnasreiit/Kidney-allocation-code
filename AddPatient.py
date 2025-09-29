from random import *
from random import randint
import random
import xlrd
import math
import numpy
import Patient
import fns
import global_vars

# simulates adding a patient to a hospital waitlist, calculating various attributes related to the patient's condition
# maintains global state of the simulation


# creates a new patient, computes relevant attributes, and updates the hospital simulation waitlist.
def AddPatient():
    import global_vars
    age = calc_age()  # Calls helper functions; generates random values for patient attributes
    city_index = calc_city()
    city = global_vars.CITYLIST[city_index]  # fetches city name
    bgroup=calc_bgroup()
    t_o_d = calc_dailysis()
    av_g = calc_avg()  # arteriovenous graft
    av_f = calc_av_fitsula()  # arteriovenous fistula
    pig_f = calc_pigf() # placement growth factor
    pr_a = calc_pra()  # panel reactive antibody
    score=calc_score(age,t_o_d,av_g,av_f,pig_f,pr_a)  # estimates allocated score
    rtime = calc_rtime(t_o_d,score)
    hosp_index,hosp,patient_adding_in_hosp_city_index,type = calc_hosp(city_index)
    lasttime = 0
    # type=hosp_type()
    while rtime<0: # Calculates removal time for the patient, ensuring it's non-negative.
        rtime = calc_rtime(t_o_d,score)
    # Instantiates a Patient object with attributes like age, city, blood group, score, hospital type, etc.
    # when the patient will be removed or discharged
    P = Patient.Patient(global_vars.CLOCK_SIM, age,city,city_index,patient_adding_in_hosp_city_index,bgroup,rtime + global_vars.CLOCK_SIM,score,hosp.name,type,pr_a,av_g,av_f,t_o_d,pig_f,lasttime,"Karnataka")
    # print(global_vars.CLOCK_SIM)
    # newly created patient is added
    global_vars.WAITLIST.append(P)
    global_vars.PATIENT_LIST.append(P)
    # sorts the WAITLIST by the kap_score attribute of each patient in descending order
    global_vars.WAITLIST.sort(reverse=True,key=lambda x: x.kap_score)

    global_vars.y=0
    # global_vars.i+=1
    #  sorts the WAITLIST by the removal_time attribute of each patient in ascending order
    global_vars.WAITLIST.sort(key=lambda x: x.removal_time)
    # NEXT_PATIENT_REMOVAL to the removal_time of the first patient in the WAITLIST (which is now the patient with the
    # earliest removal_time due to the sorting). This is the time when the next patient will be removed from the waiting list.
    global_vars.NEXT_PATIENT_REMOVAL = global_vars.WAITLIST[0].removal_time
    global_vars.NEXT_PATIENT_ARRIVAL = global_vars.CLOCK_SIM + fns.PatientInterArrivalTime()
    # adds patient P to the CITY_WAITLIST for the particular city (patient_adding_in_hosp_city_index).
    # list of waiting patients for each city, and the patient is appended to the corresponding city's waitlist
    global_vars.CITY_WAITLIST[patient_adding_in_hosp_city_index].append(P)


    # iterates over each year in the simulation
    for i in range(global_vars.years):
        if (i*365*24)< global_vars.CLOCK_SIM <=((i+1)*365*24): # tracks number of patients per year, broken down by different groups and hospitals
            global_vars.patient_15[global_vars.repnumber,i]+=1 # Increment count of a (patient_15) in simulation for given year and replication number
            global_vars.patient_each_year[global_vars.repnumber,i,:]+=1 # Increment a general patient count for the given replication and year.
            if bgroup=='A': # tracks BG and incrementS corresponding counters for each blood group and year
                global_vars.A_each_year[global_vars.repnumber,i]+=1 # ncrements the total count of patients with blood group 'A' for a specific year and replication.
                global_vars.patient_A_each_year[global_vars.repnumber,i,:]+=1 # updates all attributes of the patients with blood group 'A' for that year and replication, not just the count.
            elif bgroup=='B':
                global_vars.B_each_year[global_vars.repnumber,i]+=1
                global_vars.patient_B_each_year[global_vars.repnumber,i,:]+=1
            elif bgroup=='O':
                global_vars.O_each_year[global_vars.repnumber,i]+=1
                global_vars.patient_O_each_year[global_vars.repnumber,i,:]+=1
            else:
                global_vars.AB_each_year[global_vars.repnumber,i]+=1
                global_vars.patient_AB_each_year[global_vars.repnumber,i,:]+=1
            if type=='G':
                global_vars.hosp_g_each_year[global_vars.repnumber,i]+=1
                global_vars.patient_G_hosp_each_year[global_vars.repnumber,i,:]+=1
            elif type=='P':
                global_vars.hosp_p_each_year[global_vars.repnumber,i]+=1
                global_vars.patient_P_hosp_each_year[global_vars.repnumber,i,:]+=1

            # reset the counters for the waitlisted patients at the beginning of each year
            # At the start of each year (when CLOCK_SIM is within the range of the year),
            # the counts for each type of waitlisted patient (by blood group and hospital type) are reset to 0
            # Then, the loop iterates over the waitlist of patients.
            if (i*365*24)<global_vars.CLOCK_SIM <=((i+1)*365*24):
                global_vars.WAITLISTEDPATIENT_each_year[global_vars.repnumber,i]=0
                global_vars.WAITLISTEDPATIENT_BG_A_each_year[global_vars.repnumber,i]=0
                global_vars.WAITLISTEDPATIENT_BG_B_each_year[global_vars.repnumber,i]=0
                global_vars.WAITLISTEDPATIENT_BG_O_each_year[global_vars.repnumber,i]=0
                global_vars.WAITLISTEDPATIENT_BG_AB_each_year[global_vars.repnumber,i]=0
                global_vars.WAITLISTEDPATIENT_G_HOS_each_year[global_vars.repnumber,i]=0
                global_vars.WAITLISTEDPATIENT_P_HOS_each_year[global_vars.repnumber,i]=0

                # iterates over the entire waitlist of patients
                for j in range(len(global_vars.WAITLIST)):
                    global_vars.WAITLISTEDPATIENT_each_year[global_vars.repnumber,i]+=1
                    if global_vars.WAITLIST[j].bloodgroup=='A':
                        global_vars.WAITLISTEDPATIENT_BG_A_each_year[global_vars.repnumber,i]+=1
                    elif global_vars.WAITLIST[j].bloodgroup=='B':
                        global_vars.WAITLISTEDPATIENT_BG_B_each_year[global_vars.repnumber,i]+=1
                    elif global_vars.WAITLIST[j].bloodgroup=='O':
                        global_vars.WAITLISTEDPATIENT_BG_O_each_year[global_vars.repnumber,i]+=1
                    else:
                        global_vars.WAITLISTEDPATIENT_BG_AB_each_year[global_vars.repnumber,i]+=1
                    if global_vars.WAITLIST[j].hospital_type=='G':
                        global_vars.WAITLISTEDPATIENT_G_HOS_each_year[global_vars.repnumber,i]+=1
                    elif global_vars.WAITLIST[j].hospital_type=='P':
                        global_vars.WAITLISTEDPATIENT_P_HOS_each_year[global_vars.repnumber,i]+=1

    # if the simulation clock has passed the warm-up period
    if global_vars.CLOCK_SIM>=global_vars.warmupperiod*365*24:
        global_vars.WL[global_vars.i][0] = global_vars.CLOCK_SIM # when the patient is added to the waitlist; sheet - id
        global_vars.WL[global_vars.i][1] = age
        global_vars.WL[global_vars.i][2] = patient_adding_in_hosp_city_index #  city where the patient is being added
        if bgroup == "O": # blood group
            global_vars.WL[global_vars.i][3] = 0
        elif bgroup == "A":
            global_vars.WL[global_vars.i][3] = 1
        elif bgroup == "B":
            global_vars.WL[global_vars.i][3] = 2
        else:
            global_vars.WL[global_vars.i][3] = 3

        global_vars.WL[global_vars.i][4] = rtime
        global_vars.WL[global_vars.i][5] = score

        if type == "G":
            global_vars.WL[global_vars.i][6] = 0
        else:
            global_vars.WL[global_vars.i][6] = 1

        global_vars.WL[global_vars.i][7] = pr_a
        if pr_a in range(1, 21):
            global_vars.WL[global_vars.i][24] = 1
        elif pr_a in range(21, 80):
            global_vars.WL[global_vars.i][24] = 2
        elif pr_a in range(80, 101):
            global_vars.WL[global_vars.i][24] = 3
        else:
            global_vars.WL[global_vars.i][24] = 4

        if av_g < 0.03125:
            global_vars.WL[global_vars.i][8] = 1
        else:
            global_vars.WL[global_vars.i][8] = 0

        if av_f < 0.052:
            global_vars.WL[global_vars.i][9] = 1
        else:
            global_vars.WL[global_vars.i][9] = 0

        global_vars.WL[global_vars.i][10] = t_o_d
        if pig_f < 0.0201:
            global_vars.WL[global_vars.i][11] = 1
        else:
            global_vars.WL[global_vars.i][11] = 0

        global_vars.WLhosp[global_vars.i][0] = hosp.name
        global_vars.WL[global_vars.i][18] = hosp_index

        global_vars.WAITLIST.sort(reverse=True, key=lambda x: x.kap_score)
        k = 0
        # finds patient in WAITLIST that corresponds to current simulation time (CLOCK_SIM)
        while global_vars.WAITLIST[k].id != global_vars.CLOCK_SIM:
            global_vars.y += 1
            k += 1
        global_vars.WL[global_vars.i][12] = global_vars.y + 1
        global_vars.WL[global_vars.i][13] = global_vars.y

        global_vars.WL[global_vars.i][14] = 0
        global_vars.WL[global_vars.i][15] = 0
        global_vars.WL[global_vars.i][16] = 0
        global_vars.WL[global_vars.i][17] = 0

        if global_vars.y == 0:
            global_vars.WL[global_vars.i][14] = 0
            global_vars.WL[global_vars.i][15] = 0
            global_vars.WL[global_vars.i][16] = 0
            global_vars.WL[global_vars.i][17] = 0
        else:
            for i in range(global_vars.y):
                if global_vars.WAITLIST[i].bloodgroup == 'A':
                    global_vars.WL[global_vars.i][14] += 1
                elif global_vars.WAITLIST[i].bloodgroup == 'B':
                    global_vars.WL[global_vars.i][15] += 1
                elif global_vars.WAITLIST[i].bloodgroup == 'O':
                    global_vars.WL[global_vars.i][16] += 1
                else:
                    global_vars.WL[global_vars.i][17] += 1

        global_vars.WL[global_vars.i][19] = len(global_vars.WAITLIST)
        for i in range(len(global_vars.WAITLIST)):
            if global_vars.WAITLIST[i].bloodgroup == 'A':
                global_vars.WL[global_vars.i][20] += 1
            elif global_vars.WAITLIST[i].bloodgroup == 'B':
                global_vars.WL[global_vars.i][21] += 1
            elif global_vars.WAITLIST[i].bloodgroup == 'O':
                global_vars.WL[global_vars.i][22] += 1
            else:
                global_vars.WL[global_vars.i][23] += 1

        global_vars.y=0
        global_vars.i+=1

def calc_dailysis():  # estimates time spent in dialysis
    dailysis_time=numpy.random.exponential(260.3)
    dailysis_months = math.ceil((dailysis_time/30))
    return dailysis_months

def calc_avg():  # arteriovenous graft
    avg = random.uniform(0,1)
    return avg

def calc_av_fitsula(): # arteriovenous fistula
    avf = random.uniform(0, 1)
    return avf

def calc_pigf(): # placement growth factor
    pigf = random.uniform(0, 1)
    return pigf

def calc_pra(): # panel reactive antibody; difficulty of finding a compatible kidney for them;
    # a higher PRA value means a lower chance of finding a suitable donor
    y = random.uniform(0,1)
    if y<= 0.056:
        pra = randint(1, 20)
    elif y<=0.192:
        pra=randint(21,79)
    elif y<=0.35:
        pra= randint(80,100)
    else:
        pra=0
    return pra
    

#function score=calc_score(age); estimates allocation points
# based on scoring system
def calc_score(age,t_o_d,av_g,av_f,pig_f,pr_a):    #why taking age as parameter

    value=0
    value= value+t_o_d                         #dialyis points added

    if age<6:
        value=value+3
    elif age>=6 and age<12:
        value=value+2
    elif age>=12 and age<18:
        value=value+1                               #age points added

    if av_f<0.052:
        value=value+2         # points for with failed all AV fistual sites added

    if av_g<0.03125:
        value=value+4         #points for with failed av graft after all failed avf sites  added

    if pig_f<0.0201:
        value=value+3        # points for prev immonological graft fail added

#----------------------------------------------pra points calculatino below

    # y = random.uniform(0,1)
    # if y<=0.65:
    #     pra=rand(1)
    # elif y<=0.706:
    #     pra=(20-1)*random()+1
    # elif y<=0.842:
    #     pra=(79-21)*random()+21
    # else:
    #     pra=(100-80)*random()+80
    #
    # if pra>20:
    #     val= math.ceil((pra-20)/10)
    #     value=value+0.5*val
    #
    # score=value

    pra_point=0
    if (pr_a == 0):
        pra_point = 0
    if (pr_a >=1 and pr_a<= 20):
        pra_point = 0
    elif (pr_a>=21 and pr_a<=30):
        pra_point = 0.5
    elif (pr_a>=30 and pr_a<=40):
        pra_point = 1
    elif (pr_a>=41 and pr_a<=50):
        pra_point = 1.5
    elif (pr_a>=51 and pr_a<=60):
        pra_point = 2
    elif (pr_a>=61 and pr_a<=70):
        pra_point = 2.5
    elif (pr_a>=71 and pr_a<=80):
        pra_point = 3
    elif (pr_a>=81 and pr_a<=90):
        pra_point = 3.5
    elif (pr_a>=91 and pr_a<=100):
        pra_point = 4

    value = value + pra_point
    score = value
    return score

#-------------------------------------------------------


def calc_age():  # calculates age, bounded Gaussian distribution

    val =  math.ceil(numpy.random.normal(49.74, 7.423))
    if (val<=1):
        age_return = 1
    elif (val >=75):
        age_return = 75
    else:
        age_return = val
    return age_return


def calc_bgroup():  # uses same techniue as that of city_index
    x = random.uniform(0,1)
    if (x <=0.0795):
        bgroup = "AB"
        global_vars.BGP_AB+=1
    elif  x > 0.0795 and x <= 0.303:
        bgroup = 'B'
        global_vars.BGP_B+=1
    elif x > 0.303 and x <= 0.54166:
        bgroup = 'A'
        global_vars.BGP_A+=1
    else:
        bgroup = 'O'
        global_vars.BGP_O+=1
    return bgroup


def calc_city():  # based on propulation proportion across the state
    x = random.uniform(0, 1)
    if x < 0.0137:
        city_index = 13
    elif x>0.0137 and x<0.0319:
        city_index = 4
    elif x>0.0319 and x<0.0548:
        city_index = 2
    elif x>0.0548 and x<0.0959:
        city_index = 3
    elif x>0.0959 and x<0.146:
        city_index = 9
    elif x>0.146 and x<0.201:
        city_index = 10
    elif x>0.201 and x<0.265:
        city_index = 6
    elif x>0.265 and x<0.3287:
        city_index = 7
    elif x>0.3287 and x<0.42:
        city_index = 8
    elif x>0.42 and x<0.5114:
        city_index = 12
    elif x>0.5114 and x<0.6073:
        city_index = 1
    elif x>0.6073 and x<0.7077:
        city_index = 5
    elif x>0.7077 and x<0.8356:
        city_index = 0
    else:
        city_index = 11

    return city_index


from scipy.stats import beta

# calculate the percentile of a given KAP score within a Beta distribution
def kap_percentile(kap_score):
    kap_dist=beta(0.89, 33.99) # # Beta distribution with shape parameters alpha=0.89 and beta=33.99
    score=(kap_score-1)/371.65  # # Normalising KAP score into a [0, 1] range
    return kap_dist.cdf(score) #percentile of score; # Return the cumulative density function (CDF) value




#  calculates the "removal time" in hours for a kidney transplant scenario

def calc_rtime(t_o_d,kap_score):

    y = t_o_d * 24 * 30
    x = beta(4.38,3.51)   #removal time mean = 40.31, SD = 26.69 in months, ALSO In paper, BETA DISTN GIVEN?? but orgianl lakshmi doc says nothing about beta distn
    kap_score_percentile=kap_percentile(kap_score)
    mn=3+x.ppf(kap_score_percentile)*64  # percentile point from the Beta distribution x; a scaling factor related to the distribution of removal times.
    a=mn-0.33*mn  # range; percent-point function (PPF) is the inverse of the cumulative distribution function (CDF)
    b=mn+0.33*mn          #PPF(q)=x where CDF(x)=q
    m=mn
    alpha=2*(b+4*m-5*a)/(3*(b-a))*(1+4*(m-a)*(b-m)/((b-a)**2)) # shape parameters alpha and beta for a Beta distribution using bounds a and b and the mean m.
    betaa= 2*(5*b-4*m-a)/(3*(b-a))*(1+4*(m-a)*(b-m)/((b-a)**2))
    z=a+numpy.random.beta(alpha,betaa)*(b-a)

    return (math.ceil(z * 24*30)) #removal time now in hours because arrival time taken in hours


# determines a hospital from a list of available hospitals based on a city's index (city_index)
# assigns a type ('P' for private or 'G' for government)

def calc_hosp(city_index):  #  index of the city for which the hospital is being selected
    import global_vars
    x=random.uniform(0,1)
    rc=city_index
    L = len(global_vars.HOSPITAL_LIST[city_index])  # number of hospitals available for the specified city
    if L == 0: # no hospitals in the list for the given city
        if city_index == 0: # use hospitals from city_index = 11
            rc = 11  # Thiru
            L = len(global_vars.HOSPITAL_LIST[11])
        elif city_index == 2:
            rc = 6  # kottayam
            L = len(global_vars.HOSPITAL_LIST[6])
        elif city_index == 3:
            rc = 7 # kozhikode
            L = len(global_vars.HOSPITAL_LIST[7])
        elif city_index == 4:
            rc = 7 # kozhikode
            L = len(global_vars.HOSPITAL_LIST[7])
        elif city_index == 9:
            rc = 12 # Thrissur
            L = len(global_vars.HOSPITAL_LIST[12])
        elif city_index == 13:
            rc = 7 # kozhikode
            L = len(global_vars.HOSPITAL_LIST[7])
    r = randrange(0, L)
    # if rc==1:
    if city_index==11:  # Thiruvananthapuram
        y=random.uniform(0,1)
        if y<0.8571:
            type='P'
        else:
            type='G'
    elif city_index==7:  # Kozhikode
        y=random.uniform(0,1)
        if y<0.8:
            type='P'
        else:
            type='G'
    elif city_index==6: # kollam
        type='G'
    else:
        type='P'

    # y=random.uniform(0,1)    
    # if y<0.5:
    #     type = "G"
    # else:
    #     type = "P"
    return r,global_vars.HOSPITAL_LIST[rc][r],rc,type
   # randomly chosen index of the hospital; hospital selected based on the index r and updated city index rc
   # final city index used to fetch the hospital list
   #

