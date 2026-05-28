# Food Inspections Dashboard

This package builds a dashboard visualizing Chicago food inspection data in
a map and search widget.

The provided data is a CSV of food inspection records from 2010 to 2026,
provided by https://www.chicago.gov/city/en.html. A more extensive source note
is contained in `Source_Note.txt`.

# What the Python package does

1. Loads the CSV database "Data/Food_Inspections_20260505.csv"
2. Opens a Dash app with a map displaying food inspection results by year and facility
(selectable by user) and a search bar for the results of particular establishments by name.

# Install

Open a terminal in this folder, create and activate a virtual environment, and run:

pip install -r requirements.txt

# Run

In the activated virtual environment, run:

python inspectionapp.py

Then open the local Dash URL shown in the terminal.