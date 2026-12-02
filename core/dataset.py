import os
import pandas as pd

class DataSet:
    """ 
    Turns a csv into a dataset.
            
    Atributes:
        path (str): path to the data.
        df (pandas dataframe): The pandas dataframe.
        df_excl_time (pandas dataframe): The pandas dataframe without the time column.
        metadata (dictionary): Metadata from the csv.
        channels (dictionary): Saves the Channel items with their rows.
        header_index (int): The index of the header row.
        
    """
    def __init__(self):
        """ 
        Initalizes the Oil Starvation View.
    
        Args:
            DataManager (DataManager): Location to DataManager.
        """
        self.path = ""              # Path to the CSV file
        self.df = None              # pandas DataFrame to hold the loaded data
        self.df_excl_time = None    # DataFrame excluding 'Time' column
        self.metadata = {}          # Metadata that is located at the top of the csv files
        self.channels = {}          # Channel items with their units
        self.header_index = None    # Index of the header row

    def import_and_validate(self, path, name):
        """
        Imports and validates the Aim CSV file.

        Args:
            path (str): Path to the file.
            name (str): File name.
        """
        
        self.path = path
        self.name = name
        
        #TODO: error handling
        if not os.path.exists(self.path):
            raise FileNotFoundError(f"File not found: {self.path}")
        
        self._find_header_index_and_metadata()
        self._load()
        self._validate_not_all_zero()
        self._validate_variation()

        return self.df

    def _load(self):
        """
        Loads the file.
        """

        df = pd.read_csv(
            self.path, 
            skiprows=self.header_index,
            )
        #TODO: error handling
        if df.empty:
            raise ValueError("CSV loaded, no data found.")
        
        # First row after header is the units row
        units_row = df.iloc[0]
        self.channels = units_row.to_dict()

        # Drop units row from data and convert to numeric where possible
        df = df.iloc[1:].reset_index(drop=True)
        try:
            df = df.apply(pd.to_numeric)
        #TODO: error handling
        except Exception as e:
            raise ValueError(f"Error converting data to numeric: {e}")
        
        self.df = df
        self.df_excl_time = df.drop(columns=['Time'])
        print("[DEBUG] Data loaded successfully with shape:", self.df.shape)
        
    def _find_header_index_and_metadata(self):
        """
        Finds the index of the header row starting with 'Time'.
        """
                
        target = '"Time"'
        encountered = False
        metadata = {}
        
        with open(self.path, "r", encoding="utf-8", errors="ignore") as f:
            for i, line in enumerate(f):
                s = line.strip()
                
                # Skip empty lines
                if not s:
                    continue
                
                while s.count('"') % 2 != 0:
                    s += '\n' + next(f).strip()
                    
                if s.startswith(target):
                    if encountered:
                        self.header_index = i
                        print(f"[DEBUG] Header row found at index: {self.header_index}")
                        break
                    encountered = True

                key, value = s.split(',', 1)
                metadata[key.strip().strip('"')] = value.strip().strip('"')

                       
        if self.header_index is None:
            raise ValueError("Header row starting with 'Time' not found.")
        
        self.metadata = metadata
        print("[DEBUG] Metadata extracted:", self.metadata)
        

    def _validate_not_all_zero(self):
        """
        Validates to make sure not all numeric data is zero.
        """

        if self.df.empty:
            raise ValueError("No Numeric Data Found")
        print("[DEBUG] Numeric data check passed.")
        
        if self.df_excl_time.empty:
            raise ValueError("No Numeric Data Found (excluding 'Time' column)")
        print("[DEBUG] Numeric data check (excluding 'Time') passed.")

        if (self.df == 0).all().all():
            raise ValueError("All numeric values are 0.")
        print("[DEBUG] Non-zero data check passed.")
        
        if (self.df_excl_time == 0).all().all():
            raise ValueError("All numeric values are 0 (excluding 'Time' column).")
        print("[DEBUG] Non-zero data check (excluding 'Time') passed.")

    def _validate_variation(self):
        """
        Validates to make sure sensors aren't frozen or logs are corrupted.
        """

        if all(self.df[col].nunique() <= 1 for col in self.df.columns):
            raise ValueError("All sensors show no variation.")
        print("[DEBUG] Data variation check passed.")
        
        if all(self.df_excl_time[col].nunique() <= 1 for col in self.df_excl_time.columns):
            raise ValueError("All sensors show no variation (excluding 'Time' column).")
        print("[DEBUG] Data variation check (excluding 'Time') passed.")


