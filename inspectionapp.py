from dash import Dash, html, dcc, Input, Output, callback, dash_table
import pandas as pd
import plotly.graph_objects as go

df = pd.read_csv("Data/Food_Inspections_20260505.csv")

#formatting/sorting inspectiondate for easier filtering later
df['InspectionDate'] = pd.to_datetime(df['InspectionDate'])
df['Year'] = df['InspectionDate'].dt.year

#uppercasing all the facility types and categorizing the many facility types in the dataset into neater categories
df['Facility Type'] = df['Facility Type'].fillna('UNKNOWN').str.upper().str.strip()
def categorize_facility(ft):
    if any(f in ft for f in ['RESTAURANT', 'REST/', '/RESTAURANT', 'TAVERN', 'BAR', 'GRILL', 'LOUNGE', 'NIGHT CLUB']):
        return 'Restaurant / Bar / Club'
    if any(f in ft for f in ['GROCERY', 'CONVENIENCE', 'GAS STATION', 'RETAIL', 'DOLLAR', 'DRUG STORE', 'STORE', 'PHARMACY', 'GENERAL STORE']):
        return 'Grocery / Retail / Convenience'
    if any(f in ft for f in ['BAKERY', 'CANDY', 'PASTRY', 'DONUT', 'GELATO', 'ICE CREAM', 'DESSERT']):
        return 'Bakery / Dessert'
    if any(f in ft for f in ['CAFE', 'COFFEE', 'TEA', 'JUICE', 'SMOOTHIE', 'SHAKE', 'PROTEIN', 'MILK TEA']):
        return 'Café / Drinks'
    if any(f in ft for f in ['SCHOOL', 'UNIVERSITY', 'COLLEGE', 'CHARTER', 'CPS', 'TEACHING']):
        return 'School / University'
    if any(f in ft for f in ['DAY CARE', 'DAYCARE', 'AFTER SCHOOL', 'CHILDREN', 'KIDS', 'YOUTH']):
        return "Daycare / Children's Services"
    if any(f in ft for f in ['CATERING', 'BANQUET', 'EVENT', 'SPECIAL EVENT']):
        return 'Catering / Banquet / Events'
    if any(f in ft for f in ['MOBILE', 'TRUCK', 'PUSHCART', 'PUSH CART', 'PEDDLER', 'HOT DOG CART', 'PALETERIA']):
        return 'Mobile / Food Truck / Cart'
    if any(f in ft for f in ['NURSING HOME', 'LONG TERM CARE', 'ASSISTED LIVING', 'HOSPITAL', 'REHAB', 'HEALTH CENTER', 'SHELTER', 'SUPPORTIVE']):
        return 'Healthcare / Long-Term Care'
    if any(f in ft for f in ['CHURCH', 'FOOD PANTRY', 'PANTRY', 'SOUP KITCHEN', 'NOT FOR PROFIT', 'NON-FOR PROFIT', 'NON-PROFIT', 'CHARITY', 'OUTREACH', 'SUMMER FEEDING']):
        return 'Church / Food Pantry / Non-Profit'
    if any(f in ft for f in ['COMMISSARY', 'WAREHOUSE', 'DISTRIBUTION', 'COLD STORAGE', 'WHOLESALE', 'PACKAGED', 'VENDING']):
        return 'Commissary / Warehouse / Distribution'
    if any(f in ft for f in ['HOTEL', 'HOSTEL', 'ROOM SERVICE']):
        return 'Hotel'
    if any(f in ft for f in ['LIQUOR', 'BREWERY', 'WINERY', 'WINE', 'DISTILLERY', 'TAVERN']):
        return 'Liquor / Brewery / Winery'
    if any(f in ft for f in ['THEATER', 'THEATRE', 'STADIUM', 'MUSIC VENUE', 'ENTERTAINMENT', 'MOVIE']):
        return 'Entertainment Venue'
    if any(f in ft for f in ['GYM', 'FITNESS', 'SPA', 'HERBALIFE', 'HERBAL', 'NUTRITION', 'WEIGHT LOSS']):
        return 'Fitness / Wellness / Nutrition'
    if any(f in ft for f in ['POULTRY', 'SLAUGHTER', 'BUTCHER', 'MEAT', 'LIVE POULTRY', 'FISH MARKET']):
        return 'Butcher / Poultry / Meat Market'
    if any(f in ft for f in ['SHARED KITCHEN', 'INCUBATOR', 'COMMISSARY']):
        return 'Shared Kitchen / Incubator'
    return 'Other'

df['FacilityCategory'] = df['Facility Type'].apply(categorize_facility)

#prep for dropdowns
available_years = sorted(df['Year'].dropna().unique().astype(int))
available_categories = (df['FacilityCategory'].unique())

#labels and their colors for results (to be put on map)
labels = ['Pass', 'Fail', 'No Entry', 'Not Ready', 'Out of Business']
colors = ["#2CA02C", "#EF553B", "#FFA15A", "#FECB52", "#7F7F7F"]

# --- NEW: columns shown in the search results table, with friendly display labels ---
SEARCH_COLUMNS = ['DBA Name', 'Address', 'InspectionDate', 'Results', 'FacilityCategory', 'Violations']
SEARCH_COLUMN_LABELS = {
    'DBA Name': 'Establishment',
    'Address': 'Address',
    'InspectionDate': 'Date',
    'Results': 'Result',
    'FacilityCategory': 'Facility Type',
    'Violations': 'Violations',
}

app = Dash()

app.layout = html.Div([
    html.H2('Chicago Food Inspection Data (2010-2026)',
        style={'textAlign': 'center', 'fontFamily': 'Avenir', 'color':'#FFFFFF', 'background':'#003f5c'}),
    html.Div([
        html.Label(
            id='map-title',
            style={'fontFamily': 'Avenir', 'textAlign': 'left', 'marginRight': '40px', 'verticalAlign': 'top', 'color':'#FFFFFF'}
        ),
        #year selection dropdown
        html.Div([
            html.Label('Inspection Year', style={'fontFamily': 'Avenir', 'fontWeight': 'bold','color':'#FFFFFF'}),
            dcc.Dropdown(
                id='year-dropdown',
                options=[{'label': str(y), 'value': y} for y in available_years],
                value=2010,
                clearable=False,
                style={'width': '160px', 'fontFamily':'Avenir','fontSize': '16px'}
            ),
        ], style={'marginRight': '40px'}),
        #establishment-type selection dropdown
        html.Div([
            html.Label('Establishment Type', style={'fontFamily': 'Avenir', 'fontWeight': 'bold','color':'#FFFFFF'}),
            dcc.Dropdown(
                id='facility-dropdown',
                options=(
                    [{'label': 'All Types', 'value': 'ALL'}] +
                    [{'label': cat, 'value': cat} for cat in available_categories]
                ),
                value='ALL',
                clearable=False,
                style={'width': '280px', 'fontFamily':'Avenir'}
            ),
        ]),

    ], style={'display': 'flex', 'alignItems': 'center', 'background': '#00746c', 'padding': '12px 20px'}),

    #map
    dcc.Graph(id='inspection-map', style={'height': '85vh', 'marginBottom':'12px'}),

    html.Div(style={
        'padding': '6px 0',
        'borderTop': '3px solid #00746c',
    }),

    #search
    html.Div([
        html.H3('Establishment Inspection History',
                style={'fontFamily': 'Avenir', 'marginBottom': '8px', 'fontWeight':'bold', 'color':'#FFFFFF'}),
        html.P('Search across all years and facility types.',
               style={'fontFamily': 'Avenir', 'marginBottom': '12px', 'fontSize': '13px', 'color':'#FFFFFF'}),
        dcc.Input(
            id='search-input',
            type='text',
            placeholder='Search detailed results by establishment name...',
            debounce=True, #search happens after typing stops
            style={
                'width': '400px', 'padding': '8px 12px',
                'fontSize': '14px', 'fontFamily': 'Avenir',
                'border': '2px solid #408926', 'borderRadius': '4px',
            }
        ),
        #result counter
        html.Div(id='search-result-count',
                 style={'fontFamily': 'Avenir', 'fontSize': '13px',
                        'color': '#555', 'marginTop': '8px', 'marginBottom': '8px'}),
        html.Div(id='search-results-table'),
    ], style={
        'padding': '20px 20px',
        'background': '#4f9f2c',
    }),
])

#callback so that map changes with dropdown selections
@callback(
    Output('inspection-map', 'figure'),  
    Output('map-title', 'children'), #so that title can both dynamically update and be in the same line as the dropdowns for aesthetics 
    Input('year-dropdown', 'value'),      
    Input('facility-dropdown', 'value'),   
)

def update_map(selected_year, selected_facility):
    facility_label = 'All Types' if selected_facility == 'ALL' else selected_facility
    filtered = df[df['Year'] == selected_year]
    if selected_facility != 'ALL':
        filtered = filtered[filtered['FacilityCategory'] == selected_facility]
    filtered = filtered.copy()
    filtered['text'] = (
        filtered['DBA Name'] +
        '<br>Type: ' + filtered['FacilityCategory'] + 
        '<br>Inspection Result: ' + filtered['Results'] +
        '<br>Inspection Date: ' + filtered['InspectionDate'].dt.strftime('%m/%d/%Y')
    )

    title = html.Div([
        html.Span(f'{selected_year} Chicago Food Inspection Map',
                  style={'fontWeight': 'bold', 'fontSize': '16px'}),
        html.Br(),
        html.Span(f'{facility_label} · Click legend to toggle traces',
                  style={'fontSize': '12px'}),
    ])

    fig = go.Figure()

    for label, color in zip(labels, colors):
        df_sub = filtered[filtered['Results'] == label]
        fig.add_trace(go.Scattermapbox(
            lon=df_sub['Longitude'],
            lat=df_sub['Latitude'],
            text=df_sub['text'],
            mode='markers',
            marker=dict(color=color),
            name=label
        ))

    fig.update_layout(
        showlegend=True,
        mapbox=dict(
            center=dict(lat=41.881832, lon=-87.623177),
            zoom=10,
            style='open-street-map'
        ),
        margin=dict(l=0, r=10, t=10, b=0),
    )

    return fig, title

#search callback for results table
@callback(
    Output('search-results-table', 'children'), #populates the table
    Output('search-result-count', 'children'), #populates the count line below it
    Input('search-input', 'value'),
)
def search_establishment(query):
    #return nothing if the search box is empty or cleared
    if not query or query.strip() == '':
        return None, ''
    #not case sensitive- the database has inconsistent casing so making it case sensitive would make it too hard to find anything
    results = df[df['DBA Name'].str.contains(query.strip(), case=False, na=False)].copy()
    #sorting results by name and date in the table
    results = results.sort_values(['DBA Name', 'InspectionDate'], ascending=[True, False])
    #format date as a readable string for display in the table
    results['InspectionDate'] = results['InspectionDate'].dt.strftime('%m/%d/%Y')

    if results.empty:
        return html.P(f'No establishments found matching "{query}".',
        style={'fontFamily': 'Avenir', 'color': '#FFFFFF'}),

    #trying to display the number of results
    unique_names = results['DBA Name'].nunique()
    count_text = f'{len(results)} inspection record(s) across {unique_names} establishment(s)'

    #results display table
    table = dash_table.DataTable(
        data=results[SEARCH_COLUMNS].to_dict('records'),

        # use the friendly display labels defined at the top of the file
        columns=[{'name': SEARCH_COLUMN_LABELS[c], 'id': c} for c in SEARCH_COLUMNS],
        page_size=15,
        page_action='native',
        style_table={'overflowX': 'auto'},
        style_header={
            'fontFamily': 'Avenir',
            'fontWeight': 'bold',
            'backgroundColor': '#f0f0f0',
            'borderBottom': '2px solid #408926',
        },
        style_cell={
            'fontFamily': 'Avenir',
            'fontSize': '13px',
            'padding': '8px 12px',
            'textAlign': 'left',
            'verticalAlign': 'top',
            'whiteSpace': 'normal',
            'maxWidth': '400px',
        },

        #colors for results table
        style_data_conditional=[
            {'if': {'filter_query': '{Results} = "Pass"'}, 'color': '#2CA02C', 'fontWeight': 'bold'},
            {'if': {'filter_query': '{Results} = "Fail"'}, 'color': '#EF553B', 'fontWeight': 'bold'},
            {'if': {'filter_query': '{Results} = "No Entry"'}, 'color': '#FFA15A'},
            {'if': {'filter_query': '{Results} = "Not Ready"'}, 'color': '#FECB52'},
            {'if': {'filter_query': '{Results} = "Out of Business"'}, 'color': '#7F7F7F'},
        ],
    )

    return table, count_text

if __name__ == '__main__':
    app.run(debug=True)
