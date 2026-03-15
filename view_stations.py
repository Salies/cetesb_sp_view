import pandas as pd
import streamlit as st

st.set_page_config(page_title="CESTEB - Dados de poluentes", layout="wide")

st.title("CESTEB - Dados de poluentes")

st.write("Média mensal da concentração do poluente ao longo do tempo.")

estacoes_boas = [
    'guarulhos_pimentas',
    'ibirapuera',
    'interlagos',
    'itaim_paulista',
    'pico_do_jaragua',
    'pinheiros',
    'pq_dom_pedro_ii'
]

pretty_names = {
    'guarulhos_pimentas': 'Guarulhos - Pimentas',
    'ibirapuera': 'Ibirapuera',
    'interlagos': 'Interlagos',
    'itaim_paulista': 'Itaim Paulista',
    'pico_do_jaragua': 'Pico do Jaraguá',
    'pinheiros': 'Pinheiros',
    'pq_dom_pedro_ii': 'Parque Dom Pedro II'
}

pols_out = pd.read_csv('pollu_cetesb_sp_boas.csv')
pols_out['date'] = pd.to_datetime(pols_out['date'])
# ---

dash_tab, pm_tab, no_tab, no2_tab, nox_tab, o3_tab, raw_data_tab = st.tabs(["Dashboard", "PM2.5", "NO", "NO2", "NOX", "O3", "Dados brutos"])

# configurações pro dashboard
# filtro de data mínima
min_date = pols_out['date'].min()
max_date = pols_out['date'].max()
# filtro de poluentes
pollutants = ['pm25', 'no', 'no2', 'nox', 'o3']
pollutant_labels = {
    'pm25': 'PM2.5',
    'no': 'NO',
    'no2': 'NO2',
    'nox': 'NOX',
    'o3': 'O3'
}

with dash_tab:
    st.header("Dashboard")
    st.write("Este é o dashboard principal.")

    selected_date = st.date_input("Selecione uma data mínima", min_value=min_date, max_value=max_date, value=min_date)

    selected_pollutants = st.multiselect(
        "Selecione os poluentes",
        options=pollutants, format_func=lambda p: pollutant_labels.get(p, p), default=pollutants
    )

    selected_stations = st.multiselect(
        "Selecione as estações",
        options=estacoes_boas, format_func=lambda s: pretty_names.get(s, s), default=estacoes_boas
    )

    df_long = pd.melt(
        pols_out[(pols_out['date'] >= pd.to_datetime(selected_date)) & (pols_out['station'].isin(selected_stations))],
        id_vars=["station", "date"],                 # columns to keep
        value_vars=["pm25", "no", "no2", "nox", "o3"],  # pollutants
        var_name="pollutant",
        value_name="concentration"
    )

    df_long = df_long[df_long['pollutant'].isin(selected_pollutants)]

    df_long['station'] = df_long['station'].map(pretty_names)
    df_long['pollutant'] = df_long['pollutant'].map(pollutant_labels)
    df_long['station_pollutant'] = df_long['station'] + " | " + df_long['pollutant']
    df_long = df_long.drop(columns=['station', 'pollutant'])

    st.line_chart(df_long, x='date', y='concentration', color='station_pollutant')

with pm_tab:
    pm_df = pols_out[['station', 'date', 'pm25']].copy()
    # check to see what is the min global date where pm25 is not null
    min_pm = pm_df[pm_df['pm25'].notnull()]['date'].min()
    pm_df = pm_df[pm_df['date'] >= min_pm]

    st.header("PM2.5")
    for s in estacoes_boas:
        st.subheader(pretty_names[s])
        st.line_chart(pm_df[pm_df['station'] == s][['date', 'pm25']].set_index('date'))

with no_tab:
    no_df = pols_out[['station', 'date', 'no']].copy()
    min_no = no_df[no_df['no'].notnull()]['date'].min()
    no_df = no_df[no_df['date'] >= min_no]

    st.header("NO")
    for s in estacoes_boas:
        st.subheader(pretty_names[s])
        st.line_chart(no_df[no_df['station'] == s][['date', 'no']].set_index('date'))

with no2_tab:
    no2_df = pols_out[['station', 'date', 'no2']].copy()
    min_no2 = no2_df[no2_df['no2'].notnull()]['date'].min()
    no2_df = no2_df[no2_df['date'] >= min_no2]

    st.header("NO2")
    for s in estacoes_boas:
        st.subheader(pretty_names[s])
        st.line_chart(no2_df[no2_df['station'] == s][['date', 'no2']].set_index('date'))

with nox_tab:
    nox_df = pols_out[['station', 'date', 'nox']].copy()
    min_nox = nox_df[nox_df['nox'].notnull()]['date'].min()
    nox_df = nox_df[nox_df['date'] >= min_nox]

    st.header("NOX")
    for s in estacoes_boas:
        st.subheader(pretty_names[s])
        st.line_chart(nox_df[nox_df['station'] == s][['date', 'nox']].set_index('date'))

with o3_tab:
    o3_df = pols_out[['station', 'date', 'o3']].copy()
    min_o3 = o3_df[o3_df['o3'].notnull()]['date'].min()
    o3_df = o3_df[o3_df['date'] >= min_o3]

    st.header("O3")
    for s in estacoes_boas:
        st.subheader(pretty_names[s])
        st.line_chart(o3_df[o3_df['station'] == s][['date', 'o3']].set_index('date'))

with raw_data_tab:
    st.header("Dados brutos")
    st.dataframe(pols_out)
