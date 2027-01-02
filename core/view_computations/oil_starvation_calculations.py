def classify_oil_values(self,dataset):
    """
    Divides data into new data structures needed for various graphs.
        
    Args:
        self (object): The Oil starvation view object.
        dataset (DataSet): The dataset to perform calculations on.
    
    Returns :
        dict: The calculated values needed for the graphs.
                
    """
    df = dataset.df
    rpm = df["ECU RPM"].tolist()
    oil_pressure = (df["ECU OIL P"] * 14.504).tolist()
    lat_g = df["GPS LatAcc"].tolist()
    long_g = df["GPS LonAcc"].tolist()


    # Initalizes the variables needed to store calculated data.
    total_starvation_events = 0
    oil_upper_timed = []
    oil_lower_timed = []
    lat_g_low = []
    lon_g_low = []
    lat_g_normal = []
    lon_g_normal = []
    lat_g_high = []
    lon_g_high = []
    pressure_excess = []
    starvation_distribution_percentages = []
    starvation_distribution = { 
            0 : [], 10 : [], 20 : [], 30 : [], 40 : [], 50 : [],
            60 : [], 70 : [], 80 : [], 90 : [], 100 : [], 110 : []
        }
    starvation_distribution_rpm = {
            0 : [], 1000 : [], 2000 : [], 3000 : [], 4000 : [], 5000 : [],
            6000 : [], 7000 : [], 8000 : [], 9000 : [], 10000 : [], 11000 : [],
            12000 : [], 13000 : [], 14000 : [], 15000 : []
        }
    starvation_distribution_keys = list(starvation_distribution)
    starvation_distribution_rpm_keys = list(starvation_distribution_rpm)


    # Finds the upper and lower limit of each data point and scales it.
    for i in range(len(rpm)):
        for j in range(len(self.oil_operating_RPM)):
            if rpm[i] >= self.oil_operating_RPM[j]:
                rpm_index = j
            else:
                break
        oil_upper_timed.append(self.oil_operating_upper[rpm_index] * 100)
        oil_lower_timed.append(self.oil_operating_lower[rpm_index] * 100)

        # Classifies each g-force data point acording to that moments pressure limits.
    for i in range(len(lat_g)):
        
        for j in range(len(self.oil_operating_RPM)):
                          
            if round(rpm[i],-3) <= self.oil_operating_RPM[j]:
        
                if oil_pressure[i] < self.oil_operating_lower[j]:
                    lat_g_low.append(lat_g[i])
                    lon_g_low.append(long_g[i])
                elif oil_pressure[i] > self.oil_operating_upper[j]:
                    lat_g_high.append(lat_g[i])
                    lon_g_high.append(long_g[i])
                else:
                    lat_g_normal.append(lat_g[i])
                    lon_g_normal.append(long_g[i])
        
                break

    # Calculates the averages for each pressure classification.
    low_percent = len(lat_g_low)/len(lat_g)*100
    normal_percent = len(lat_g_normal)/len(lat_g)*100
    high_percent = len(lat_g_high)/len(lat_g)*100

        # Calculates the excess oil pressure at each data point and records the starvation for distribution graph.
    for i in range(len(rpm)):

        excess_current_scaled = (oil_pressure[i]*100 - (oil_lower_timed[i] + oil_upper_timed[i]) / 2 )
        excess_current = excess_current_scaled / -100
        pressure_excess.append(excess_current_scaled)

        if  0 < excess_current < 110 :
            starvation_distribution[round(excess_current, -1)].append(excess_current)
            starvation_distribution_rpm[round(rpm[i], -3)].append(excess_current)
            total_starvation_events += 1
 
        
            
    avg_excess = (sum(pressure_excess) / len(pressure_excess) / 100 )
        
        
    for i in range (len(starvation_distribution)):
        
        starvation_distribution_percentages.append(len(starvation_distribution[i*10])/total_starvation_events*100)
    return {
    "total_starvation_events": total_starvation_events,
    "oil_upper_timed": oil_upper_timed,
    "oil_lower_timed": oil_lower_timed,
    "lat_g_low": lat_g_low,
    "lon_g_low": lon_g_low,
    "lat_g_normal": lat_g_normal,
    "lon_g_normal": lon_g_normal,
    "lat_g_high": lat_g_high,
    "lon_g_high": lon_g_high,
    "pressure_excess": pressure_excess,
    "low_percent": low_percent,
    "normal_percent": normal_percent,
    "high_percent": high_percent,
    "avg_excess": avg_excess,
    "starvation_distribution_percentages": starvation_distribution_percentages,
    "starvation_distribution": starvation_distribution,
    "starvation_distribution_rpm": starvation_distribution_rpm,
    "starvation_distribution_keys": starvation_distribution_keys,
    "starvation_distribution_rpm_keys": starvation_distribution_rpm_keys
}