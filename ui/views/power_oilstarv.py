import dearpygui.dearpygui as dpg
from core.view_computations.oil_starvation_calculations import classify_oil_values
from core.StatefulView import StatefulView, Saved
from core.save_management import save_project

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
    """

    # Limits for oil pressures set by user 
    oil_operating_upper = Saved(lambda: [0,29,45,60,70,85,95,100,110,115])
    oil_operating_lower = Saved(lambda: [0,10,14,14,30,60,70,75,75,75])
    oil_operating_rpm = Saved(lambda: [0,1000,2000,3000,4000,6000,8000,10000,12000,14000])

    def __init__(self, DataManager):
        """ 
        Initalizes the Oil Starvation View.

        Args:
            DataManager (DataManager): Location to DataManager.
        """

            
        self.ds = DataManager.get_dataset(0)
        self.df = self.ds.df
        self.path = self.ds.path
        self.current_graph = None  # Holds the tag of the current graph being shown.

        # The Default Limits for Oil Pressures
        self.oil_default_upper = [0,29,45,60,70,85,95,100,110,115]
        self.oil_default_lower = [0,10,14,14,30,60,70,75,75,75]

        #The Limits for Oil Pressures set by user
        self.oil_operating_upper = [0,29,45,60,70,85,95,100,110,115]
        self.oil_operating_lower = [0,10,14,14,30,60,70,75,75,75]
        self.oil_operating_RPM = [0,1000,2000,3000,4000,6000,8000,10000,12000,14000]
        
    def show_graph(self, showing_graph):

        """
        Changes displayed graph.

        Args: 
            showing_graph (string): The tag of the window you want to display.
        """ 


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

        if self.path == "":
             
            dpg.add_text("Oil Starvation Analysis", parent=parent_tag)
            dpg.add_separator(parent=parent_tag)
            dpg.add_text("Load a file to see data.", 
                     tag="oil_starvation_placeholder", parent=parent_tag) 
        else:
            self.refresh()

    def reset_oil_graphs(self):
        """
        Updates graphs in the Oil Starvation View.
        """

        
        classify_oil_values(self)  # Calls function to recalulate data

        # Updates Graph data
        dpg.set_value("rpm vs oil upper", [self.oil_operating_rpm, self.oil_operating_upper])
        dpg.set_value("rpm vs oil lower", [self.oil_operating_rpm, self.oil_operating_lower])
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
        self.reset_saved("oil_operating_lower")
        self.reset_saved("oil_operating_upper")

        # Resets the menu to display the reseted values.
        for i in range(len(self.oil_operating_rpm)):

            dpg.set_value(
                f"lower_{i}",
                self.oil_operating_lower[i]
            )

            dpg.set_value(
                f"upper_{i}",
                self.oil_operating_upper[i]
            )

        self.reset_oil_graphs()  # Updates the graphs.
       
    def update_graphs(self):
        """
        Changes the Upper and Lower limit of allowed oil pressure then calls reset_oil_graphs.
        """

        for i in range(len(self.oil_operating_rpm)):
            self.oil_operating_lower[i] = dpg.get_value(f'lower_{i}')
            self.oil_operating_upper[i] = dpg.get_value(f'upper_{i}')

        self.reset_oil_graphs() 

    def refresh(self):
        """
        Called after new data loads to update content.
        """

        if dpg.does_item_exist("oil_starvation_placeholder"):
            dpg.delete_item("oil_starvation_placeholder")
        
        # Pulls needed data from pandas dataframe.
        self.time = self.df["Time"].tolist()
        self.rpm = self.df["ECU RPM"].tolist()
        self.oil_pressure = (self.df["ECU OIL P"] * 14.504).tolist()
        self.oil_p_scaled = (self.df["ECU OIL P"] * 14.504 * 100).tolist()
        self.lat_g = self.df["GPS LatAcc"].tolist()
        self.lat_g_scaled = (self.df["GPS LatAcc"] * 10).tolist()
        self.long_g_scaled = (self.df["GPS LonAcc"] * 10).tolist()
        self.long_g = self.df["GPS LonAcc"].tolist()
        self.rad_temp = (self.df["ECU ECT"] * 100).tolist()
        classify_oil_values(self)
                                 
                                  
        # Creates graph selection menu bar.
        with dpg.menu_bar(tag="Oil Starvation Menu Bar"):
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

                for i in range(len(self.oil_operating_rpm)):

                    dpg.add_text(f"{self.oil_operating_rpm[i]} RPM")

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

                    dpg.add_separator()

                
        
        with dpg.child_window(tag="Rpm & Oil Pressure graph", show=False, border=False):
            with dpg.plot(label="Rpm & Oil Pressure", height=-1, width=-1, crosshairs=True):
                    
                dpg.add_plot_legend()
        
                        
                dpg.add_plot_axis(dpg.mvXAxis, label="Time")
                dpg.add_plot_axis(dpg.mvYAxis, label="", tag="y_axis_rpm_and_oil")
                dpg.add_line_series(x=self.time, y=self.oil_p_scaled, label="Oil Pressure (PSI) X 100", parent="y_axis_rpm_and_oil")
                dpg.add_line_series(x=self.time, y=self.rpm, label="RPM", parent="y_axis_rpm_and_oil")
                dpg.add_line_series(x=self.time, y=self.oil_upper_timed, tag = "Oil Upper Limit Timed", label="Oil Pressure Upper Limit", parent="y_axis_rpm_and_oil")
                dpg.add_line_series(x=self.time, y=self.oil_lower_timed, tag = "Oil Lower Limit Timed", label="Oil Pressure Lower Limit", parent="y_axis_rpm_and_oil")
                dpg.add_line_series(x=self.time, y=self.pressure_excess, tag = "Excess Oil Pressure", label=f"Excess Oil Pressure ({self.avg_excess:.1f})", parent="y_axis_rpm_and_oil")
                dpg.add_line_series(x=self.time, y=self.rad_temp, label="Temp (C) X 100", parent="y_axis_rpm_and_oil")
                
        with dpg.child_window(tag="G-forces & Oil Pressure graph", show=False, border=False):
                            
            with dpg.plot(label="G-forces & Oil Pressure", height=-1, width=-1, crosshairs=True):
                            
                dpg.add_plot_legend()
                
                                
                dpg.add_plot_axis(dpg.mvXAxis, label="Time")
                dpg.add_plot_axis(dpg.mvYAxis, label="", tag="y_axis_Gforce_and_oil")
                dpg.add_line_series(x=self.time, y=self.oil_pressure, label="Oil Pressure (PSI)", parent="y_axis_Gforce_and_oil")
                dpg.add_line_series(x=self.time, y=self.long_g_scaled, label="longitudinal G (Forward/Backward) X 10", parent="y_axis_Gforce_and_oil")
                dpg.add_line_series(x=self.time, y=self.lat_g_scaled, label="lateral G (Left/Right) X 10", parent="y_axis_Gforce_and_oil")
        
        with dpg.child_window(tag="G-forces & Low Oil Pressure plot", show=False, border=False):
            with dpg.plot(label="G-forces & Low Oil Pressure Events", height=-1, width=-1, crosshairs=True):
                            
                dpg.add_plot_legend()
                
                                
                dpg.add_plot_axis(dpg.mvXAxis, label="<-- Turning Right  / Turning Left -->")
                dpg.add_plot_axis(dpg.mvYAxis, label="<-- Breaking / Accelerating -->", tag="y_axis_Gforce_low_oil")

                dpg.add_scatter_series(x=self.lat_g_low,
                                       y=self.lon_g_low, 
                                       tag = "Oil Pressure Low", 
                                       label=f"Oil Pressure Low ({self.low_percent:.1f}%)", 
                                       parent="y_axis_Gforce_low_oil"
                                       )
                
                dpg.add_scatter_series(x=self.lat_g_normal, 
                                       y=self.lon_g_normal, 
                                       tag = "Oil Pressure Normal", 
                                       label=f"Oil Pressure Normal ({self.normal_percent:.1f}%)", 
                                       parent="y_axis_Gforce_low_oil"
                                       )
                
                dpg.add_scatter_series(x=self.lat_g_high, 
                                       y=self.lon_g_high, 
                                       tag = "Oil Pressure High", 
                                       label=f"Oil Pressure High ({self.high_percent:.1f}%)", 
                                       parent="y_axis_Gforce_low_oil"
                                       )             
                   
        
        with dpg.child_window(tag="Rpm vs Oil Pressure plot", show=False, border = False):
            with dpg.plot(label="Rpm vs Oil Pressure", height=-1, width=-1, crosshairs=True):
                            
                dpg.add_plot_legend()
                
                                
                dpg.add_plot_axis(dpg.mvXAxis, label="RPM")
                dpg.add_plot_axis(dpg.mvYAxis, label="Oil Pressure", tag="y_axis_rpm_vs_oil")
                dpg.add_scatter_series(x=self.rpm, y=self.oil_pressure, label="Oil Pressure (PSI)", parent="y_axis_rpm_vs_oil")

                dpg.add_line_series(x=self.oil_operating_rpm,
                                    y=self.oil_operating_upper, 
                                    tag="rpm vs oil upper",
                                    label="Oil Pressure Upper Limit (PSI)", 
                                    parent="y_axis_rpm_vs_oil"
                                    )
                
                dpg.add_line_series(x=self.oil_operating_rpm, 
                                    y=self.oil_operating_lower, 
                                    tag="rpm vs oil lower",
                                    label="Oil Pressure Lower Limit (PSI)", 
                                    parent="y_axis_rpm_vs_oil"
                                    )

                
        with dpg.child_window(tag="Oil Starvation distrobution Graph", show=False, border=False):
            with dpg.plot(label="Oil Starvation Distrobution", height=-1, width=-1, crosshairs=True):
                            
                dpg.add_plot_legend()
                

                dpg.add_plot_axis(dpg.mvXAxis, label="Oil pressure excess")
                dpg.add_plot_axis(
                    dpg.mvYAxis,
                    label="Percentage of starvation in Pressure Zone",
                    tag="Starvation_percentage_axis",
                )
                dpg.add_bar_series(
                    self.starvation_distrobution_keys,
                    self.starvation_distrobution_percentages,
                    parent="Starvation_percentage_axis",
                    tag="Starvation Distrobution Bars",
                    weight=6.0,
                )
                dpg.add_line_series(
                    x = self.starvation_distrobution_keys, 
                    y = self.starvation_distrobution_percentages,
                    parent="Starvation_percentage_axis",
                    tag="Starvation distrobution line",
                )

                

        # Assigns colours for g-force ggplot.       
        # RED - Low pressure
        with dpg.theme() as red_theme:
            with dpg.theme_component(dpg.mvScatterSeries):
                dpg.add_theme_color(
                    dpg.mvPlotCol_MarkerFill,
                    (255, 0, 0, 255),
                    category=dpg.mvThemeCat_Plots
                )
                dpg.add_theme_color(
                    dpg.mvPlotCol_MarkerOutline,
                    (255, 0, 0, 255),
                    category=dpg.mvThemeCat_Plots
                )
        
        # GREEN - Normal pressure
        with dpg.theme() as green_theme:
            with dpg.theme_component(dpg.mvScatterSeries):
                dpg.add_theme_color(
                        dpg.mvPlotCol_MarkerFill,
                        (0, 255, 0, 255),
                        category=dpg.mvThemeCat_Plots
                )
                dpg.add_theme_color(
                    dpg.mvPlotCol_MarkerOutline,
                    (0, 255, 0, 255),
                    category=dpg.mvThemeCat_Plots
                )
        
        # YELLOW - High pressure
        with dpg.theme() as yellow_theme:
            with dpg.theme_component(dpg.mvScatterSeries):
                dpg.add_theme_color(
                    dpg.mvPlotCol_MarkerFill,
                    (143, 0, 255, 255),
                    category=dpg.mvThemeCat_Plots
                )
                dpg.add_theme_color(
                    dpg.mvPlotCol_MarkerOutline,
                    (143, 0, 255, 255),
                    category=dpg.mvThemeCat_Plots
                )
        
        dpg.bind_item_theme("Oil Pressure Low", red_theme)
        dpg.bind_item_theme("Oil Pressure Normal", green_theme)
        dpg.bind_item_theme("Oil Pressure High", yellow_theme)

        
