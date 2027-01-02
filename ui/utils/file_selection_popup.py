import dearpygui.dearpygui as dpg
def file_selection_popup(imported_files,max_files,display_graph):
    """Pop-up window containing all imported datasets as checkboxes appears. When the OK is clicked, display_selection() is called.

Args:
    imported_files (dict): Containes dataset IDs as keys and dataset objects as values.
    max_files (int): Maximum number of datasets the user can select.
    display_graph (callable): Called with the selected dataset IDs.
    """
    checkboxes ={}
    with dpg.window(width= 600, no_resize=True, no_move=True, no_collapse=True, modal=True,tag="selection_file_popup"):
            dpg.add_spacer(height=40)
            for i, (dataset_id, dataset) in enumerate(imported_files.items()):
                    name_width = dpg.get_text_size(dataset.name)[0]
                    row_width = name_width + 30
                    row_x = (600 - row_width) / 2                    
                    with dpg.group(horizontal=True, pos=[row_x, 95 + i * 25]):
                         dpg.add_text(dataset.name)
                         checkboxes[dataset_id] = dpg.add_checkbox()
            error_y = 95 + len(checkboxes) * 25
            dpg.add_text("",tag="selection_error",color=(255, 100, 100, 255),pos=[20, error_y],)
            buttons_y = error_y + 30
            with dpg.group(horizontal=True, horizontal_spacing=12, pos=[214, buttons_y]):
                     dpg.add_button(label="OK", width=80, callback=lambda:display_selection(checkboxes,max_files,display_graph))
            dpg.add_spacer(height=40)
def display_selection(checkboxes, max_files,display_graph):  
        """
        receives selected dataset IDs and check if it repects the view requirement
        Shows an error message if the selection is invalid. Otherwise, closes the pop-up window and calls display_graph() with the selected dataset IDs.

Args:
    checkboxes (dict): Contains dataset IDs as keys and checkbox IDs as values.
    max_files (int): Maximum number of datasets the user can select.
    display_graph (callable): Called with the selected dataset IDs if selection is succesfull.
"""      
        selected_ids = []
        for dataset_id, checkbox_id in checkboxes.items():
                    if dpg.get_value(checkbox_id):
                        selected_ids.append(dataset_id)
        if not selected_ids or len(selected_ids) > max_files:
            if max_files == 0:
                message = "This view does not accept files."
            elif not checkboxes:
                message = "No files are available to select."
            elif not selected_ids:
                message = "Select at least one file."
            elif len(selected_ids) > max_files:
                message = f"Select at most {max_files} files. You selected {len(selected_ids)}."
        
            dpg.set_value("selection_error", message)
            return
        dpg.delete_item("selection_file_popup")
        display_graph(selected_ids)