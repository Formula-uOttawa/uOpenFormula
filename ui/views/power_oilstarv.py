import dearpygui.dearpygui as dpg
from core.view_computations.oil_starvation_calculations import classify_oil_values
import ui.utils.file_selection_popup as file_selection_popup
import pandas as pd
from core.dataset import DataSet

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
        dataset_limits (Dict) : Each key represents a graph tag and each value represents the corresponding maximum number of files.
        selected_graph_datasets (Dict) :  Each key represents a graph tag and each value represents a list of selected datasets IDs.
    """

    def __init__(self, DataManager):
        """ 
        Initalizes the Oil Starvation View.

        Args:
            DataManager (DataManager): Location to DataManager.
        """

            
        self.DataManager = DataManager
        self.ds = None
        self.df = None
        self.path = None
        self.current_graph = None  # Holds the tag of the current graph being shown.

        # The Default Limits for Oil Pressures
        self.oil_default_upper = [0,29,45,60,70,85,95,100,110,115]
        self.oil_default_lower = [0,10,14,14,30,60,70,75,75,75]

        #The Limits for Oil Pressures set by user
        self.oil_operating_upper = [0,29,45,60,70,85,95,100,110,115]
        self.oil_operating_lower = [0,10,14,14,30,60,70,75,75,75]
        self.oil_operating_RPM = [0,1000,2000,3000,4000,6000,8000,10000,12000,14000]

        self.dataset_limits = {
            "Rpm & Oil Pressure graph" : 1,
            "G-forces & Oil Pressure graph" : 1,
            "G-forces & Low Oil Pressure plot" : 10,
            "Rpm vs Oil Pressure plot" : 5,
            "Oil Starvation distribution Graph" : 3


        }
        self.selected_graph_datasets={
            "Rpm & Oil Pressure graph" : [],
            "G-forces & Oil Pressure graph" : [],
            "G-forces & Low Oil Pressure plot" : [],
            "Rpm vs Oil Pressure plot" : [],
            "Oil Starvation distribution Graph" : []

        }

        self.graph_data_configuration = {
    "Rpm & Oil Pressure graph": {
        "combine": False,
        "calculation_function": self.oil_data_calculation,
        "series": [
            {
                "x": "Time",
                "y": "ECU OIL P",
                "x_source": "raw",
                "y_source": "raw",
                "scale": 14.504 * 100,
                "type": dpg.add_line_series,
                "label": "Oil Pressure (PSI) X 100",
                "parent": "y_axis_rpm_and_oil"
            },
            {
                "x": "Time",
                "y": "ECU RPM",
                "x_source": "raw",
                "y_source": "raw",
                "scale": 1,
                "type": dpg.add_line_series,
                "label": "RPM",
                "parent": "y_axis_rpm_and_oil"
            },
            {
                "x": "Time",
                "y": "oil_upper_timed",
                "x_source": "raw",
                "y_source": "calculated",
                "scale": 1,
                "type": dpg.add_line_series,
                "label": "Oil Pressure Upper Limit",
                "parent": "y_axis_rpm_and_oil"
            },
            {
                "x": "Time",
                "y": "oil_lower_timed",
                "x_source": "raw",
                "y_source": "calculated",
                "scale": 1,
                "type": dpg.add_line_series,
                "label": "Oil Pressure Lower Limit",
                "parent": "y_axis_rpm_and_oil"
            },
            {
                "x": "Time",
                "y": "pressure_excess",
                "x_source": "raw",
                "y_source": "calculated",
                "scale": 1,
                "type": dpg.add_line_series,
                "label": "Excess Oil Pressure",
                "parent": "y_axis_rpm_and_oil"
            },
            {
                "x": "Time",
                "y": "ECU ECT",
                "x_source": "raw",
                "y_source": "raw",
                "scale": 100,
                "type": dpg.add_line_series,
                "label": "Temp (C) X 100",
                "parent": "y_axis_rpm_and_oil"
            }
        ]
    },

    "G-forces & Oil Pressure graph": {
        "combine": False,
        "calculation_function": None,
        "series": [
            {
                "x": "Time",
                "y": "ECU OIL P",
                "x_source": "raw",
                "y_source": "raw",
                "scale": 14.504,
                "type": dpg.add_line_series,
                "label": "Oil Pressure (PSI)",
                "parent": "y_axis_Gforce_and_oil"
            },
            {
                "x": "Time",
                "y": "GPS LonAcc",
                "x_source": "raw",
                "y_source": "raw",
                "scale": 10,
                "type": dpg.add_line_series,
                "label": "Longitudinal G X 10",
                "parent": "y_axis_Gforce_and_oil"
            },
            {
                "x": "Time",
                "y": "GPS LatAcc",
                "x_source": "raw",
                "y_source": "raw",
                "scale": 10,
                "type": dpg.add_line_series,
                "label": "Lateral G X 10",
                "parent": "y_axis_Gforce_and_oil"
            }
        ]
    },
    "G-forces & Low Oil Pressure plot": {
        "combine": True,
        "calculation_function": self.oil_data_calculation,
        "series": [
            {
                "x": "lat_g_low",
                "y": "lon_g_low",
                "x_source": "calculated",
                "y_source": "calculated",
                "scale": 1,
                "type": dpg.add_scatter_series,
                "label": "Oil Pressure Low",
                "percentage": "low_percent",
                "parent": "y_axis_Gforce_low_oil",
                "colour": "red"
            },
            {
                "x": "lat_g_normal",
                "y": "lon_g_normal",
                "x_source": "calculated",
                "y_source": "calculated",
                "scale": 1,
                "type": dpg.add_scatter_series,
                "label": "Oil Pressure Normal",
                "percentage": "normal_percent",
                "parent": "y_axis_Gforce_low_oil",
                "colour": "green"
            },
            {
                "x": "lat_g_high",
                "y": "lon_g_high",
                "x_source": "calculated",
                "y_source": "calculated",
                "scale": 1,
                "type": dpg.add_scatter_series,
                "label": "Oil Pressure High",
                "percentage": "high_percent",
                "parent": "y_axis_Gforce_low_oil",
                "colour": "yellow"
            }
        ]
    },
    "Rpm vs Oil Pressure plot": {
        "combine": False,
        "calculation_function": None,
        "colour_per_file": True,
        "series": [
            {
                "x": "ECU RPM",
                "y": "ECU OIL P",
                "x_source": "raw",
                "y_source": "raw",
                "scale": 14.504,
                "type": dpg.add_scatter_series,
                "label": "Oil Pressure (PSI)",
                "parent": "y_axis_rpm_vs_oil"
            }
        ]
    },
    "Oil Starvation distribution Graph": {
        "combine": False,
        "calculation_function": self.oil_data_calculation,
        "colour_per_file": True,
        "series": [
            {
                "x": "starvation_distribution_keys",
                "y": "starvation_distribution_percentages",
                "x_source": "calculated",
                "y_source": "calculated",
                "scale": 1,
                "type": dpg.add_bar_series,
                "label": "Oil Starvation Distribution",
                "parent": "Starvation_percentage_axis"
            },
            {
                "x": "starvation_distribution_keys",
                "y": "starvation_distribution_percentages",
                "x_source": "calculated",
                "y_source": "calculated",
                "scale": 1,
                "type": dpg.add_line_series,
                "label": "Oil Starvation Distribution",
                "parent": "Starvation_percentage_axis"
            }
        ]
    }
}

        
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

        if not self.DataManager.get_datasets():
             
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


        # Updates Graph data
        dpg.set_value("rpm vs oil upper", [self.oil_operating_RPM, self.oil_operating_upper])
        dpg.set_value("rpm vs oil lower", [self.oil_operating_RPM, self.oil_operating_lower])

        for graph, dataset_ids in self.selected_graph_datasets.items():
            config = self.graph_data_configuration[graph]
            if dataset_ids and config["calculation_function"] is not None:
                self.display_graph(dataset_ids, graph, update=True)

        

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
        """
        Called after new data loads to update content.
        """

        if dpg.does_item_exist("oil_starvation_placeholder"):
            dpg.delete_item("oil_starvation_placeholder")
        
        
                                 
                                  
        # Creates graph selection menu bar.
        with dpg.menu_bar(tag="Oil Starvation Menu Bar"):
            dpg.add_menu_item(label="Rpm & Oil Pressure", callback=lambda:self.on_selected_graph("Rpm & Oil Pressure graph"))
            dpg.add_menu_item(label="G-forces & Oil Pressure", callback=lambda:self.on_selected_graph("G-forces & Oil Pressure graph"))
            dpg.add_menu_item(label="G-forces & Low Oil Pressure Events", callback=lambda:self.on_selected_graph("G-forces & Low Oil Pressure plot"))
            dpg.add_menu_item(label="Rpm vs Oil Pressure", callback=lambda:self.on_selected_graph("Rpm vs Oil Pressure plot"))
            dpg.add_menu_item(label="Oil Starvation Distribution Graph", callback=lambda:self.on_selected_graph("Oil Starvation distribution Graph"))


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

                    dpg.add_separator()

                
        
        with dpg.child_window(tag="Rpm & Oil Pressure graph", show=False, border=False):
            with dpg.plot(label="Rpm & Oil Pressure", height=-1, width=-1, crosshairs=True):
                    
                dpg.add_plot_legend()
        
                        
                dpg.add_plot_axis(dpg.mvXAxis, label="Time")
                dpg.add_plot_axis(dpg.mvYAxis, label="", tag="y_axis_rpm_and_oil")
               
        with dpg.child_window(tag="G-forces & Oil Pressure graph", show=False, border=False):
                            
            with dpg.plot(label="G-forces & Oil Pressure", height=-1, width=-1, crosshairs=True):
                            
                dpg.add_plot_legend()
                
                                
                dpg.add_plot_axis(dpg.mvXAxis, label="Time")
                dpg.add_plot_axis(dpg.mvYAxis, label="", tag="y_axis_Gforce_and_oil")
                
        with dpg.child_window(tag="G-forces & Low Oil Pressure plot", show=False, border=False):
            with dpg.plot(label="G-forces & Low Oil Pressure Events", height=-1, width=-1, crosshairs=True):
                            
                dpg.add_plot_legend()
                
                                
                dpg.add_plot_axis(dpg.mvXAxis, label="<-- Turning Right  / Turning Left -->")
                dpg.add_plot_axis(dpg.mvYAxis, label="<-- Breaking / Accelerating -->", tag="y_axis_Gforce_low_oil")

                
        
        with dpg.child_window(tag="Rpm vs Oil Pressure plot", show=False, border = False):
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

                
        with dpg.child_window(tag="Oil Starvation distribution Graph", show=False, border=False):
            with dpg.plot(label="Oil Starvation Distribution", height=-1, width=-1, crosshairs=True):
                            
                dpg.add_plot_legend()
                

                dpg.add_plot_axis(dpg.mvXAxis, label="Oil pressure excess")
                dpg.add_plot_axis(
                    dpg.mvYAxis,
                    label="Percentage of starvation in Pressure Zone",
                    tag="Starvation_percentage_axis",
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
        self.pressure_themes ={
            "red" : red_theme,
            "green" : green_theme,
            "yellow": yellow_theme
        }

    def on_selected_graph(self, graph_to_display) :
        """
        Checks if the datasets have already been selected for the graph.
        If yes, displays the graph o therwise opens the dataset selection pop-up.
        Args : 
        graph_to_display (str) : Tag of the graph selected by the user.
        """
        max_files = self.dataset_limits[graph_to_display]
        selected_datasets = self.selected_graph_datasets[graph_to_display]
        if (selected_datasets):
            self.show_graph(graph_to_display)
        else:
            file_selection_popup.file_selection_popup(self.DataManager.get_datasets(),max_files, lambda selected_ids :self.display_graph(selected_ids,graph_to_display))

    def display_graph(self,datasets,graph_to_display, update=False):
        """
        takes the selected datasets and plots their data according to their configuration. Combines datasets and performs calculations if needed. 
        Updates series if needed. Otherwise, creates the series, displays the graph and saves the selected dataset IDs.
        Args :
        datasets (list): List of selected dataset IDs.
        graph_to_display (str): Tag of the graph to display or update.
        update (bool): Determines whether to update or create new  data series. 

        """
        """


Args:
    
"""
        config = self.graph_data_configuration[graph_to_display]
        selected_datasets={}
        for dataset_id in datasets:
            dataset = self.DataManager.get_dataset(dataset_id)
            selected_datasets[dataset_id]= dataset
        if config["combine"] :
            combined_dataset = DataSet()
            combined_dataset.df = pd.concat(
            [dataset.df for dataset in selected_datasets.values()],ignore_index=True)

            selected_datasets = {"combined": combined_dataset}
        self.calculated_data = {}
        for dataset_id, dataset in selected_datasets.items():
            if config["calculation_function"] is not None:
                self.calculated_data[dataset_id] = (
                config["calculation_function"](dataset)
            )
            sources = {
            "raw": dataset.df,
            "calculated": self.calculated_data.get(dataset_id, {})
        }
            for i,series in enumerate(config["series"]):
                x_source = sources[series["x_source"]]
                y_source = sources[series["y_source"]]                
                x = list(x_source[series["x"]])
                y = list(y_source[series["y"]])
                y = [value * series["scale"] for value in y]
                label = series["label"]
                if config.get("colour_per_file", False):
                    label = f"{label} - {dataset.name}"
                if "percentage" in series:
                    percentage = self.calculated_data[dataset_id][series["percentage"]]
                    label = f"{label} ({percentage:.1f}%)"
                tag = f"{graph_to_display}_{dataset_id}_{i}"
                if update:
                    dpg.set_value(tag, [x, y])
                    dpg.configure_item(tag, label=label)
                    continue
                series_id = series["type"](x,y,label=label,parent=series["parent"],tag=tag)
                if "colour" in series:
                    dpg.bind_item_theme(series_id,self.pressure_themes[series["colour"]])
        if not update:
            self.show_graph(graph_to_display)        
            self.selected_graph_datasets[graph_to_display]=datasets

    def oil_data_calculation(self,dataset):
        """
        calculate the oil pressure data required for the graphs using the current pressure limits.
        Args :
        dataset (DataSet) : dataset to perform calculations on.
        Returns :
        dict : Calculated oil pressure values, classifications, percentages and starvation distributions.
        """
        return classify_oil_values(self,dataset)
    
        
                


        
