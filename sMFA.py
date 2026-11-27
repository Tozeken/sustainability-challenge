# -*- coding: utf-8 -*-
"""
Created on Thu Nov 19 11:31:15 2026

@author: defin
"""
#%%
import pandas as pd
import numpy as np
#%%

EV_input = pd.read_excel("Personenauto's.xlsx").transpose()

EV_input = EV_input.set_index([0,1,2])

EV_input = EV_input.drop(EV_input.columns[-5:], axis = 1)
a = np.array(EV_input.iloc[0])
EV_input = EV_input.drop(EV_input.index[0])
EV_input.columns = a

EV_input = EV_input.fillna(0)
EV_input = EV_input.rename(index = {"Number of vehicles in the fleet (1)" : "Stock", "Inflow (2)" : "Inflow", "Outflow (3)" : "Ouflow"})