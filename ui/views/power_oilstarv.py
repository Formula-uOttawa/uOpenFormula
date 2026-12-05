import dearpygui.dearpygui as dpg
from core.view_computations.oil_starvation_calculations import classify_oil_values

class OilStarvationView:
    """ 
    View for OilStarvation.
            
    Atributes:
        ds (DataSet): Location to Inital Dataset.
        df (DataFrame): Location to data from the Inital Dataset in Pandas format.
        path (String): File path for inital Dataset.
        current_graph (String): Tag of the window of the graph being shown.
        oil_default_upper (list): Default upper oil pressure limit.
        oil_default_lower (list): Default lower oil pressure limit.
        oil_operating_upper (list): User's upper oil pressure limit.
        oil_operating_lower (list): User's lower oil pressure limit.
        oil_operating_rpm (list): Rpm Zones.
        time (List): Time data column from DataFrame.
        rpm (List): RPM data column from DataFrame.
        oil_pressure (List): Oil Pressure data column from DataFrame.
        oip_pressure_scaled (List): Oil Pressure data column from DataFrame X 100.
        lat_g (List): lateral G-force data column from DataFrame.
        lat_g_scaled (List): lateral G-force data column from DataFrame X 10.
        long_g (List): Longitudinal G-force data column from DataFrame.
        long_g_scaled (List): Longitudinal G-force data column from DataFrame X 10.
        rad_temp (List): Coolant Temperature data column from DataFrame.
        selected_ids_by_graph (Dict) : Stores the selected dataset IDs for each graph.
        selected_dataset_ids(List) : Stores datasets' ID for each file selected and confirmed.
        plotted_ids_by_graph (Dict) : Stores datasets' ID for each file that was plotted on the graph.
    """

    def __init__(self, DataManager):
        """ 
        Initalizes the Oil Starvation View.

        Args:
            DataManager (DataManager): Location to DataManager.
        """

        self.max_files = 2  # Temporary limit for testing
        self.ds = None
        self.DataManager = DataManager
        self.selected_dataset_ids=[]
        self.df = None
        self.path = ""
        self.current_graph = None  # Holds the tag of the current graph being shown.
        self.plotted_ids_by_graph = {}
        self.selected_ids_by_graph = {}

        # The Default Limits for Oil Pressures
        self.oil_default_upper = [0,29,45,60,70,85,95,100,110,115]
        self.oil_default_lower = [0,10,14,14,30,60,70,75,75,75]

        #The Limits for Oil Pressures set by user
        self.oil_operating_upper = [0,29,45,60,70,85,95,100,110,115]
        self.oil_operating_lower = [0,10,14,14,30,60,70,75,75,75]
        self.oil_operating_RPM = [0,1000,2000,3000,4000,6000,8000,10000,12000,14000]

    def update_graph(
        self, selected_ids, tag_prefix, x_data_key, y_data_key, y_axis_tag, *,
        add_series, y_scale=1.0, calculated=None, label=None,
    ):
        """ 
                Updates one plot series for ecah selected datasets and remove the one that are deselected.
        
                Args:
                    selected_ids (List): Datasets' IDs for each file selected and confirmed.
                    tag_prefix (String) : Prefix's tag to create a unqiue series tag.
                    x_data_key(String) : CSV column name or calculated-data key for X values.
                    y_data_key (String) : CSV column name or calculated-data key for Y values.
                    y_axis_tag (String): Tag of the Y-axis that owns the plotted series.
                    add_series (Callable): Dear PyGui function used to create a series.
                    y_scale (Float): Multiplier applied to Y values read from a CSV column.
                    calculated (dict, optional): values that are already calculated fo the dataset otherwise take from the CSV columns.
                    label (String, optional): Text placed before the dataset name in the legend.
                """
        previous_ids = self.plotted_ids_by_graph.get(tag_prefix, set())
        current_ids = set(selected_ids)

        for dataset_id in previous_ids - current_ids:
            series_tag = f"{tag_prefix}{dataset_id}"
            if dpg.does_item_exist(series_tag):
                dpg.delete_item(series_tag)

        for dataset_id in selected_ids:
            dataset = self.DataManager.get_dataset(dataset_id)
            series_tag = f"{tag_prefix}{dataset_id}"

            if calculated is None:
                x_values = dataset.df[x_data_key].tolist()
                y_values = (dataset.df[y_data_key] * y_scale).tolist()
            else:
                x_values = calculated[dataset_id][x_data_key]
                y_values = calculated[dataset_id][y_data_key]

            if dpg.does_item_exist(series_tag):
                dpg.set_value(series_tag, [x_values, y_values])
            else:
                series_label = f"{label} — {dataset.name}" if label else dataset.name
                add_series(
                    x=x_values, y=y_values, tag=series_tag, label=series_label,
                    parent=y_axis_tag
                )

        self.plotted_ids_by_graph[tag_prefix] = current_ids

    def update_rpm_vs_oil(self, selected_ids):
        """ 
                        Plot RPM against oil pressure for each selected file.
                
                        Args:
                            selected_ids (List): Datasets' IDs for each file selected and confirmed.
        """
        self.update_graph(
            selected_ids=selected_ids, tag_prefix="oil_rpm_pressure_",
            x_data_key="ECU RPM", y_data_key="ECU OIL P", y_axis_tag="y_axis_rpm_vs_oil",
            add_series=dpg.add_scatter_series, y_scale=14.504,
        )

    def update_gforces_and_oil(self, selected_ids):
        """ 
                Plot oil pressure and longitudinal and lateral G-forces over time for each selected file.
                        
                Args:
                    selected_ids (List): Datasets' IDs for each file selected and confirmed.
        """
        self.update_graph(
            selected_ids=selected_ids, tag_prefix="gforce_oil_",
            x_data_key="Time", y_data_key="ECU OIL P", y_axis_tag="y_axis_Gforce_and_oil",
            add_series=dpg.add_line_series, y_scale=14.504, label="Oil pressure (PSI)",
        )
        self.update_graph(
            selected_ids=selected_ids, tag_prefix="gforce_longitudinal_",
            x_data_key="Time", y_data_key="GPS LonAcc", y_axis_tag="y_axis_Gforce_and_oil",
            add_series=dpg.add_line_series, y_scale=10, label="Longitudinal G × 10",
        )
        self.update_graph(
            selected_ids=selected_ids, tag_prefix="gforce_lateral_",
            x_data_key="Time", y_data_key="GPS LatAcc", y_axis_tag="y_axis_Gforce_and_oil",
            add_series=dpg.add_line_series, y_scale=10, label="Lateral G × 10",
        )
    def _get_oil_results(self, selected_ids, fields):
        """ 
                    Calculate oil-pressure results for each selected file and return the requested fields by dataset ID.
                            
                    Args:
                        selected_ids (List): Datasets' IDs for each file selected and confirmed.
                        fields (String) : Requested fields to keep for the graph.
            """
        results = {}

        for dataset_id in selected_ids:
            self.df = self.DataManager.get_dataset(dataset_id).df
            self.time = self.df["Time"].tolist()
            self.rpm = self.df["ECU RPM"].tolist()
            self.oil_pressure = (self.df["ECU OIL P"] * 14.504).tolist()
            self.oil_p_scaled = [value * 100 for value in self.oil_pressure]
            self.lat_g = self.df["GPS LatAcc"].tolist()
            self.long_g = self.df["GPS LonAcc"].tolist()
            self.lat_g_scaled = [value * 10 for value in self.lat_g]
            self.long_g_scaled = [value * 10 for value in self.long_g]
            self.rad_temp = (self.df["ECU ECT"] * 100).tolist()

            classify_oil_values(self)
            results[dataset_id] = {
                field: list(getattr(self, field)) for field in fields
            }

        return results

    def update_rpm_and_oil(self, selected_ids):
        """ 
                Plot RPM, oil pressure, coolant temperature, and pressure limits over time.
                                
                Args:
                    selected_ids (List): Datasets' IDs for each file selected and confirmed.
       """
        series = (
            ("rpm_time_", "rpm", "RPM"),
            ("oil_time_", "oil_p_scaled", "Oil pressure (PSI) × 100"),
            ("temp_time_", "rad_temp", "Temperature (°C) × 100"),
            ("oil_upper_time_", "oil_upper_timed", "Oil pressure upper limit"),
            ("oil_lower_time_", "oil_lower_timed", "Oil pressure lower limit"),
            ("oil_excess_time_", "pressure_excess", "Excess oil pressure"),
        )
        fields = ["time"] + [field for _, field, _ in series]
        results = self._get_oil_results(selected_ids, fields)

        for tag, field, label in series:
            self.update_graph(
                selected_ids=selected_ids, tag_prefix=tag, x_data_key="time",
                y_data_key=field, y_axis_tag="y_axis_rpm_and_oil",
                add_series=dpg.add_line_series, calculated=results, label=label,
            )

    def update_low_oil_events(self, selected_ids):
        """ 
                Plot lateral and longitudinal G-forces grouped by oil pressure level for each selected file.
                                        
                Args:
                    selected_ids (List): Datasets' IDs for each file selected and confirmed.
               """
        series = (
            ("oil_low_", "lat_g_low", "lon_g_low", "Low pressure"),
            ("oil_normal_", "lat_g_normal", "lon_g_normal", "Normal pressure"),
            ("oil_high_", "lat_g_high", "lon_g_high", "High pressure"),
        )
        fields = [field for _, x, y, _ in series for field in (x, y)]
        results = self._get_oil_results(selected_ids, fields)

        for tag, x, y, label in series:
            self.update_graph(
                selected_ids=selected_ids, tag_prefix=tag, x_data_key=x,
                y_data_key=y, y_axis_tag="y_axis_Gforce_low_oil",
                add_series=dpg.add_scatter_series, calculated=results, label=label,
            )

    def update_oil_distribution(self, selected_ids):
        """ 
                Plot the percentage of samples in each oil-pressure excess range for each selected file.
                                                
                Args:
                    selected_ids (List): Datasets' IDs for each file selected and confirmed.
        """
        x = "starvation_distrobution_keys"
        y = "starvation_distrobution_percentages"
        results = self._get_oil_results(selected_ids, [x, y])

        self.update_graph(
            selected_ids=selected_ids, tag_prefix="oil_distribution_bars_", x_data_key=x,
            y_data_key=y, y_axis_tag="Starvation_percentage_axis",
            add_series=dpg.add_bar_series, calculated=results, weight=6.0,
        )
        self.update_graph(
            selected_ids=selected_ids, tag_prefix="oil_distribution_line_", x_data_key=x,
            y_data_key=y, y_axis_tag="Starvation_percentage_axis",
            add_series=dpg.add_line_series, calculated=results,
        )
    def update_tab(self, graph, selected_ids):
        """ 
            Update the given graph and record which datasets it displays.
                                                        
            Args:
                graph (String) : The graph that  we want to show.
                selected_ids (List): Datasets' IDs for each file selected and confirmed.
        """
        # Gives each graph tag its update method
        update_methods = {
            "Rpm vs Oil Pressure plot": self.update_rpm_vs_oil,
            "Rpm & Oil Pressure graph": self.update_rpm_and_oil,
            "G-forces & Oil Pressure graph": self.update_gforces_and_oil,
            "G-forces & Low Oil Pressure plot": self.update_low_oil_events,
            "Oil Starvation distrobution Graph": self.update_oil_distribution,
        }
        #Upades the tab selected
        update_methods[graph](selected_ids)
        self.selected_ids_by_graph[graph] = list(selected_ids)
    def show_graph(self, showing_graph):

        """
        Changes displayed graph.

        Args: 
            showing_graph (string): The tag of the window you want to display.
        """ 
        if not dpg.does_item_exist(showing_graph):
             print(f"Graph hasn't been created yet: {showing_graph}")
             return
        
        plotted_ids = self.selected_ids_by_graph.get(showing_graph, [])
        if self.selected_dataset_ids and plotted_ids != self.selected_dataset_ids:
            self.update_tab(showing_graph, self.selected_dataset_ids)

        # Hides current graph
        if self.current_graph is not None :
             dpg.hide_item(self.current_graph)

        self.current_graph = showing_graph

        dpg.show_item(showing_graph)
        
    def build(self, parent_tag):
        """
        Called once to populate the window.
        
        Args:
            parent_tag (String): Tag of the view window.
        """
        self.parent_tag = parent_tag
        dpg.add_text("Load a file to see data.",tag="oil_starvation_placeholder", parent=parent_tag) 
        
        with dpg.child_window(tag="Rpm vs Oil Pressure plot", show=False, border = False, parent=parent_tag):
                    with dpg.plot(label="Rpm vs Oil Pressure", height=-1, width=-1, crosshairs=True):
                                    
                        dpg.add_plot_legend()
                        
                                        
                        dpg.add_plot_axis(dpg.mvXAxis, label="RPM")
                        dpg.add_plot_axis(dpg.mvYAxis, label="Oil Pressure", tag="y_axis_rpm_vs_oil")
                        
        
                        dpg.add_line_series(x=self.oil_operating_RPM,
                                            y=self.oil_operating_upper, 
                                            tag="rpm vs oil upper",
                                            label="Oil Pressure Upper Limit (PSI)", 
                                            parent="y_axis_rpm_vs_oil"
                                            )
                        
                        dpg.add_line_series(x=self.oil_operating_RPM, 
                                            y=self.oil_operating_lower, 
                                            tag="rpm vs oil lower",
                                            label="Oil Pressure Lower Limit (PSI)", 
                                            parent="y_axis_rpm_vs_oil"
                                            )
        with dpg.child_window(tag="G-forces & Oil Pressure graph", show=False, border=False, parent=parent_tag):
          with dpg.plot(label="G-forces & Oil Pressure", height=-1, width=-1, crosshairs=True):
             dpg.add_plot_legend()
             dpg.add_plot_axis(dpg.mvXAxis, label="Time")
             dpg.add_plot_axis(dpg.mvYAxis, label="", tag="y_axis_Gforce_and_oil")
             dpg.add_line_series(x=[], y=[], label="Oil Pressure (PSI)", parent="y_axis_Gforce_and_oil",tag="gforce_oil_pressure")
        with dpg.child_window(tag="Rpm & Oil Pressure graph", show=False, border=False, parent=parent_tag):
          with dpg.plot(label="Rpm & Oil Pressure", height=-1, width=-1, crosshairs=True):
               dpg.add_plot_legend()
               dpg.add_plot_axis(dpg.mvXAxis, label="Time", tag="x_axis_rpm_and_oil")
               dpg.add_plot_axis(dpg.mvYAxis, label="", tag="y_axis_rpm_and_oil")
               dpg.add_line_series([], [], tag="s_oil_scaled", label="Oil Pressure (PSI) X 100", parent="y_axis_rpm_and_oil")
               dpg.add_line_series([], [], tag="s_rpm", label="RPM", parent="y_axis_rpm_and_oil")
               dpg.add_line_series([], [], tag="Oil Upper Limit Timed", label="Oil Pressure Upper Limit", parent="y_axis_rpm_and_oil")
               dpg.add_line_series([], [], tag="Oil Lower Limit Timed", label="Oil Pressure Lower Limit", parent="y_axis_rpm_and_oil")
               dpg.add_line_series([], [], tag="Excess Oil Pressure", label="Excess Oil Pressure", parent="y_axis_rpm_and_oil")
               dpg.add_line_series([], [], tag="s_temp", label="Temp (C) X 100", parent="y_axis_rpm_and_oil")

        with dpg.child_window(tag="G-forces & Low Oil Pressure plot", show=False, border=False, parent=parent_tag):
            with dpg.plot(label="G-forces & Low Oil Pressure Events", height=-1, width=-1, crosshairs=True):
              dpg.add_plot_legend()
              dpg.add_plot_axis(dpg.mvXAxis, label="<-- Turning Right / Turning Left -->", tag="x_axis_Gforce_low_oil")
              dpg.add_plot_axis(dpg.mvYAxis, label="<-- Braking / Accelerating -->", tag="y_axis_Gforce_low_oil")
              dpg.add_scatter_series([], [], tag="Oil Pressure Low", label="Oil Pressure Low", parent="y_axis_Gforce_low_oil")
              dpg.add_scatter_series([], [], tag="Oil Pressure Normal", label="Oil Pressure Normal", parent="y_axis_Gforce_low_oil")
              dpg.add_scatter_series([], [], tag="Oil Pressure High", label="Oil Pressure High", parent="y_axis_Gforce_low_oil")
        with dpg.child_window(tag="Oil Starvation distrobution Graph", show=False, border=False, parent=parent_tag):
             with dpg.plot(label="Oil Starvation Distrobution", height=-1, width=-1, crosshairs=True):
                dpg.add_plot_legend()
                dpg.add_plot_axis(dpg.mvXAxis, label="Oil pressure excess", tag="x_axis_starvation")
                dpg.add_plot_axis(dpg.mvYAxis, label="Percentage of starvation in Pressure Zone", tag="Starvation_percentage_axis")
                dpg.add_bar_series([], [], parent="Starvation_percentage_axis", tag="Starvation Distrobution Bars", weight=6.0)
                dpg.add_line_series([], [], parent="Starvation_percentage_axis", tag="Starvation distrobution line")
        for tag, color in [("Oil Pressure Low", (255,0,0,255)), ("Oil Pressure Normal", (0,255,0,255)), ("Oil Pressure High", (143,0,255,255))]:
            with dpg.theme() as th:
                with dpg.theme_component(dpg.mvScatterSeries):
                    dpg.add_theme_color(dpg.mvPlotCol_MarkerFill, color, category=dpg.mvThemeCat_Plots)
                    dpg.add_theme_color(dpg.mvPlotCol_MarkerOutline, color, category=dpg.mvThemeCat_Plots)
            dpg.bind_item_theme(tag, th)
               
     
    
              
        


    # Creates graph selection menu bar.
        with dpg.menu_bar(tag="Oil Starvation Menu Bar",parent=parent_tag):
                dpg.add_menu_item(label="Rpm & Oil Pressure", callback=lambda:self.show_graph("Rpm & Oil Pressure graph"))
                dpg.add_menu_item(label="G-forces & Oil Pressure", callback=lambda:self.show_graph("G-forces & Oil Pressure graph"))
                dpg.add_menu_item(label="G-forces & Low Oil Pressure Events", callback=lambda:self.show_graph("G-forces & Low Oil Pressure plot"))
                dpg.add_menu_item(label="Rpm vs Oil Pressure", callback=lambda:self.show_graph("Rpm vs Oil Pressure plot"))
                dpg.add_menu_item(label="Oil Starvation Distrobution Graph", callback=lambda:self.show_graph("Oil Starvation distrobution Graph"))
    
    
                #Creates drop down to change pressure limits.
                with dpg.menu(tag="Change Safe Pressure Range", label="Change Safe Pressure Range"):  
                    with dpg.group(horizontal=True):
                        dpg.add_button(label="Update", callback=lambda: self.update_graphs(), width = 185)
                        dpg.add_button(label="Reset", callback=lambda: self.reset_oil_ranges(), width = 185)
    
                    for i in range(len(self.oil_operating_RPM)):
    
                        dpg.add_text(f"{self.oil_operating_RPM[i]} RPM")
    
                        with dpg.group(horizontal=True):
                            dpg.add_input_float(
                                tag = f"lower_{i}",
                                label = "Lower",
                                width = 140,
                                default_value = self.oil_operating_lower[i],
                                min_value=0,
                                min_clamped=True,
                                step = 1.0
                            )
    
                            dpg.add_input_float(
                                tag = f"upper_{i}",
                                label = "Upper",
                                width = 140,
                                default_value = self.oil_operating_upper[i],
                                min_value=0,
                                min_clamped=True,
                                step = 1.0
                            )
    
    
        

    def reset_oil_graphs(self):
        """
        Updates graphs in the Oil Starvation View.
        """
        if self.df is None:
            return

        
        classify_oil_values(self)  # Calls function to recalulate data

        # Updates Graph data
        dpg.set_value("rpm vs oil upper", [self.oil_operating_RPM, self.oil_operating_upper])
        dpg.set_value("rpm vs oil lower", [self.oil_operating_RPM, self.oil_operating_lower])
        dpg.set_value("Oil Pressure Low", [self.lat_g_low, self.lon_g_low])
        dpg.set_value("Oil Pressure Normal", [self.lat_g_normal, self.lon_g_normal])
        dpg.set_value("Oil Pressure High", [self.lat_g_high, self.lon_g_high])
        dpg.set_value("Oil Upper Limit Timed", [self.time, self.oil_upper_timed])
        dpg.set_value("Oil Lower Limit Timed", [self.time, self.oil_lower_timed])
        dpg.set_value("Excess Oil Pressure", [self.time, self.pressure_excess])

        # Updates Graph Labels
        dpg.configure_item("Excess Oil Pressure", label=f"Excess Oil Pressure ({self.avg_excess:.1f})")
        dpg.configure_item("Oil Pressure Low", label=f"Oil Pressure Low ({self.low_percent:.1f}%)")
        dpg.configure_item("Oil Pressure Normal", label=f"Oil Pressure Normal ({self.normal_percent:.1f}%)")
        dpg.configure_item("Oil Pressure High", label=f"Oil Pressure High ({self.high_percent:.1f}%)")

    def reset_oil_ranges(self):
        """
        Changes the Upper and Lower limit of allowed oil pressure back to default values.
        """

        # Resets the values to their defaults.
        self.oil_operating_lower = self.oil_default_lower.copy()
        self.oil_operating_upper = self.oil_default_upper.copy()

        # Resets the menu to display the reseted values.
        for i in range(len(self.oil_default_lower)):

            dpg.set_value(
                f"lower_{i}",
                self.oil_default_lower[i]
            )

            dpg.set_value(
                f"upper_{i}",
                self.oil_default_upper[i]
            )

        self.reset_oil_graphs()  # Updates the graphs.
       
    def update_graphs(self):
        """
        Changes the Upper and Lower limit of allowed oil pressure then calls reset_oil_graphs.
        """

        # Gets the new limits from menu.
        for i in range(len(self.oil_operating_RPM)):
            self.oil_operating_lower[i] = dpg.get_value(f'lower_{i}')
            self.oil_operating_upper[i] = dpg.get_value(f'upper_{i}')

        self.reset_oil_graphs()  # Updates graphs with new limits.

    def refresh(self):
     if self.df is None:
        return
     if dpg.does_item_exist("oil_starvation_placeholder"):
        dpg.delete_item("oil_starvation_placeholder")

     self.time = self.df["Time"].tolist()
     self.rpm = self.df["ECU RPM"].tolist()
     self.oil_pressure = (self.df["ECU OIL P"] * 14.504).tolist()
     dpg.set_value("gforce_oil_pressure", [self.time, self.oil_pressure])
     self.oil_p_scaled = (self.df["ECU OIL P"] * 14.504 * 100).tolist()
     self.lat_g = self.df["GPS LatAcc"].tolist()
     self.lat_g_scaled = (self.df["GPS LatAcc"] * 10).tolist()
     self.long_g = self.df["GPS LonAcc"].tolist()
     self.long_g_scaled = (self.df["GPS LonAcc"] * 10).tolist()
     self.rad_temp = (self.df["ECU ECT"] * 100).tolist()
     classify_oil_values(self)

     dpg.set_value("s_oil_scaled", [self.time, self.oil_p_scaled])
     dpg.set_value("s_rpm", [self.time, self.rpm])
     dpg.set_value("s_temp", [self.time, self.rad_temp])
     self.reset_oil_graphs()  
     dpg.set_value("Starvation Distrobution Bars", [self.starvation_distrobution_keys, self.starvation_distrobution_percentages])
     dpg.set_value("Starvation distrobution line", [self.starvation_distrobution_keys, self.starvation_distrobution_percentages])


        
