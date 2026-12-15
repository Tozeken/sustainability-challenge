# -*- coding: utf-8 -*-
"""
Created on Thu Nov 19 11:31:15 2026

@author: defin
"""
#%%
import pandas as pd
import numpy as np
#%%

pEV_input = pd.read_excel("Personenauto's.xlsx").transpose()



months = 10 #Months in the RVO database, currently 10 (Jan-Oct)
def EV_data_prep(df):
    df = df.set_index([0,1,2])
    df = df.drop(df.columns[-5:], axis = 1)
    a = np.array(df.iloc[0])
    df = df.drop(df.index[0])
    df.columns = a
    df = df.fillna(0)
    df = df.rename(index = {"Number of vehicles in the fleet (1)" : "Stock", "Inflow (2)" : "Inflow", "Outflow (3)" : "Outflow"})    
    df = df[df.columns[-months:]]
    return df

pEV_monthly = EV_data_prep(pEV_input)

Stocks = pEV_monthly.loc[(["Stock"])]["31 October 2026"]
pEV_2026 = pEV_monthly.loc[(["Inflow", "Outflow"])].sum(axis = 1)
pEV_2026 = pd.concat([pEV_2026,Stocks])

#%%

battery_chemistry = pd.Series([0.08,0.06,0.11,0.09,0.25,0.41], index = ["NCA","NMC532","NMC622", "NMC721", "NMC811", "LFP"])

pd.["Lithium", "Cobalt", "Nickel", "Manganese", "Natural Graphite", "Antimony"]
["LFP", "NCA", "NMC111", "NMC523", "NMC622", "NMC811", "NMC955", "Li-Sulphur", "Li-Air"]


