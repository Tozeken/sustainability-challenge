# -*- coding: utf-8 -*-
"""
Created on Thu Nov 19 11:31:15 2026

@author: defin
"""
#%%
import pandas as pd
import numpy as np
#%%

pEV_input = pd.read_excel("Personenauto's.xlsx").transpose() #Passenger electric vehicles
lcEV_input = pd.read_excel("LichteBedrijfsauto's.xlsx").transpose()#Light Commercial electric vehicles
hcEV_input = pd.read_excel("ZwareBedrijfsauto's.xlsx").transpose() #Heavy Commercial electric vehicles
busEV_input = pd.read_excel("Bussen.xlsx").transpose() #Electric Buses

months = 10 #Months in the RVO database, currently 10 (Jan-Oct)
def EV_data_prep(df):
    if type(df.iloc[1,2]) == str:
        df = df.set_index([0,1,2])
    df = df.drop(df.columns[-5:], axis = 1)
    Materials = np.array(df.iloc[0])
    df = df.drop(df.index[0])
    df.columns = Materials
    df = df.fillna(0)
    df = df.rename(index = {"Number of vehicles in the fleet (1)" : "Stock", "Inflow (2)" : "Inflow", "Outflow (3)" : "Outflow"})    
    df = df[df.columns[-months:]]
    return df

def EV_MFA_units(df):
    df_monthly = EV_data_prep(df)
    Stocks = df_monthly.loc[(["Stock"])]["31 October 2026"]
    df_2026 = df_monthly.loc[(["Inflow", "Outflow"])].sum(axis = 1)
    df_2026 = pd.concat([df_2026,Stocks])
    return df_2026

pEV_2026 = EV_MFA_units(pEV_input)
lcEV_2026 = EV_MFA_units(lcEV_input)
hcEV_2026 = EV_MFA_units(hcEV_input)
busEV_2026 = EV_MFA_units(busEV_input)

pEV_input = None
lcEV_input = None
hcEV_input = None
busEV_input = None

#%%

Materials = ["Lithium", "Cobalt", "Nickel", "Manganese", "Natural Graphite", "Antimony"]
Chemistries = ["LFP", "NCA", "NMC111", "NMC523", "NMC622", "NMC811", "NMC955", "Li-Sulphur", "Li-Air"]

battery_chemistry = pd.Series([0.08,0.06,0.11,0.09,0.25,0.41], index = ["NCA","NMC523","NMC622", "NMC721", "NMC811", "LFP"])
material_intensities= pd.DataFrame([[1.1,0,0,0,11.83,0],
[1.04,1.25,6.66,0,10.71,0],
[1.42,3.5,3.49,3.26,10.99,0],
[1.38,2.05,5.07,2.85,10.86,0],
[1.2,1.76,5.27,1.64,10.61,0],
[1.13,0.84,6.66,0.78,6.88,0],
[1.02,0.39,6.7,0.35,6.88,0],
[1.74,0,0,0,0,0],
[1.09,0,0,0,0,0]], index = Chemistries, columns = Materials)/10 #Divided by ten because the material intensities are per 10kWh

pEV_material_intensity = pd.Series(index = Materials)

for i in Materials:
    dotproduct = 0
    for j in battery_chemistry.index:
        if j == "NMC721":
            dotproduct += material_intensities.loc["NMC523",i] * battery_chemistry["NMC523"] # Right now the excel sheet mistakenly calculates NMC721 material intensity with NMC523 data, to make the code work I copy this for now
        else:
            dotproduct += material_intensities.loc[j,i] * battery_chemistry[j]
    pEV_material_intensity[i] = dotproduct

#Right now, material intensities are the same for all vehicle types
lcEV_material_intensity = pEV_material_intensity
hcEV_material_intensity = pEV_material_intensity
busEV_material_intensity= pEV_material_intensity

Powertrain = ["BEV", "FCEV", "PHEV"]

pEV_Segment = ["A", "B", "C", "D", "E"]
lcEV_Segment = ["Small", "Medium", "Big", "Extra big", "Pick-up"]
hcEV_Segment = ["Heavy duty vehicles Small", "Heavy duty vehicles Medium", "Heavy duty vehicles Big", "Tractor Normal",	"Tractor Heavy", "Heavy duty vehicles Heavy-special"]
busEV_Segment = ["Bus"]
Flowtype = ["Inflow", "Outflow", "Stock"]

pEV_capacity = pd.Series([33.6, 53.5, 84, 81, 100,0,0,0,0,0,0.8, 5, 15, 25,0.11332], index = pd.MultiIndex.from_product([Powertrain,pEV_Segment]))
lcEV_capacity = pd.Series([50,70,75,84.4,80,0,0,0,0,0,19.7, 14.8, 16.5, 16.5,11.8], index = pd.MultiIndex.from_product([Powertrain,lcEV_Segment]))
hcEV_capacity = pd.Series([80,160,350,550,600,500,0,0,0,0,0,0,0.8,2,0,60,60,0], index = pd.MultiIndex.from_product([Powertrain,hcEV_Segment]))
busEV_capacity = pd.Series([250, 0, 0], index = pd.MultiIndex.from_product([Powertrain,busEV_Segment])) #Neither PHEV or FCEV are really added to stock anymore and data has been difficult to find

def EV_MFA_to_materials(EV_data, Subtypes, capacities, material_intensities):
    df_materials = pd.DataFrame(index = pd.MultiIndex.from_product([Flowtype, Powertrain, Subtypes], names = ["Flow/Stock", "Powertrain", "Segment"]), columns = Materials)
    for i in Materials:
        for j in Powertrain:
            for k in Subtypes:
                for l in Flowtype:
                    df_materials.loc[(l,j,k),i] = EV_data[l,j,k] * capacities[j,k] * material_intensities[i]
    return df_materials

pEV_CRMs = EV_MFA_to_materials(pEV_2026, pEV_Segment, pEV_capacity, pEV_material_intensity)
lcEV_CRMs = EV_MFA_to_materials(lcEV_2026, lcEV_Segment, lcEV_capacity, lcEV_material_intensity)
hcEV_CRMs = EV_MFA_to_materials(hcEV_2026, hcEV_Segment, hcEV_capacity, hcEV_material_intensity)
busEV_CRMs = EV_MFA_to_materials(busEV_2026, busEV_Segment, busEV_capacity, busEV_material_intensity)
